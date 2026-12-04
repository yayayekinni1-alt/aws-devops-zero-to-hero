import boto3
import json
import logging
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

ec2_client = boto3.client('ec2')
config_client = boto3.client('config')

def lambda_handler(event, context):
    compliance_status = "COMPLIANT"
    annotation = "Detailed monitoring is enabled."

    # ✅ Step 1: Check if invokingEvent exists BEFORE accessing it
    if 'invokingEvent' not in event:
        logger.error("❌ ERROR: 'invokingEvent' not found in event!")
        logger.error(f"Received event keys: {list(event.keys())}")
        return {
            "status": "failed",
            "error": "Missing 'invokingEvent' — use the correct AWS Config test event format",
            "received_keys": list(event.keys())
        }

    try:
        config = json.loads(event['invokingEvent'])
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse invokingEvent JSON: {e}")
        return {"status": "failed", "error": f"Invalid JSON in invokingEvent: {str(e)}"}

    # ✅ Step 2: Safely extract values instead of assuming they exist
    configuration_item = config.get("configurationItem", {})
    if not configuration_item:
        logger.warning("No configurationItem found in invokingEvent")
        return {"status": "skipped", "reason": "No configurationItem in event"}

    instance_id = configuration_item.get("configuration", {}).get("instanceId")
    if not instance_id:
        logger.warning("No instanceId found in event")
        return {"status": "skipped", "reason": "No instanceId in event"}

    logger.info(f"🔍 Checking monitoring for instance: {instance_id}")

    # ✅ Step 3: Fetch instance with graceful handling for missing instances
    try:
        response = ec2_client.describe_instances(InstanceIds=[instance_id])
    except ClientError as e:
        error_code = e.response['Error']['Code']
        if error_code in ('InvalidInstanceID.NotFound', 'InvalidInstanceID.Malformed'):
            msg = f"Instance {instance_id} not found or invalid in this region"
            logger.warning(msg)
            return {"status": "skipped", "reason": msg}
        raise

    # ✅ Step 4: Safely extract instance data
    reservations = response.get('Reservations', [])
    if not reservations:
        return {"status": "skipped", "reason": f"No reservations found for {instance_id}"}
    
    instances = reservations[0].get('Instances', [])
    if not instances:
        return {"status": "skipped", "reason": f"No instance data found for {instance_id}"}
    
    instance = instances[0]
    monitoring_state = instance.get('Monitoring', {}).get('State', "disabled")

    # ✅ Step 5: Check compliance
    if monitoring_state != "enabled":
        compliance_status = "NON_COMPLIANT"
        annotation = "Detailed monitoring is NOT enabled on this EC2 instance."

    # ✅ Step 6: Build evaluation result
    evaluation = {
        'ComplianceResourceType': 'AWS::EC2::Instance',
        'ComplianceResourceId': instance_id,
        'ComplianceType': compliance_status,
        'Annotation': annotation,
        'OrderingTimestamp': config.get('notificationCreationTime')
    }

    logger.info(f"✅ Result: {compliance_status} — {annotation}")

    # ✅ Step 7: Send result to AWS Config (only when running from Config)
    result_token = event.get('resultToken')
    if result_token and result_token != "":
        config_client.put_evaluations(
            Evaluations=[evaluation],
            ResultToken=result_token
        )
        return {"status": "evaluated", "result": compliance_status, "annotation": annotation}
    else:
        # Running from Lambda test console — just return result
        return {"status": "test-mode", "evaluation": evaluation}
