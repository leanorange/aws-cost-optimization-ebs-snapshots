import boto3

def lambda_handler(event, context):
    ec2 = boto3.client('ec2')

    # Get all snapshots owned by this AWS account
    response = ec2.describe_snapshots(OwnerIds=['self'])
    snapshots = response['Snapshots']

    # Get all active EC2 instance IDs
    instances_response = ec2.describe_instances(
        Filters=[{'Name': 'instance-state-name', 'Values': ['running']}]
    )
    active_instance_ids = set()
    for reservation in instances_response['Reservations']:
        for instance in reservation['Instances']:
            active_instance_ids.add(instance['InstanceId'])

    # Loop through each snapshot and check if it's stale
    for snapshot in snapshots:
        snapshot_id = snapshot['SnapshotId']
        volume_id = snapshot.get('VolumeId')

        # Case 1: Snapshot has no volume at all → delete it
        if not volume_id:
            ec2.delete_snapshot(SnapshotId=snapshot_id)
            print(f"Deleted snapshot {snapshot_id} — no volume attached")
            continue

        # Case 2: Snapshot has a volume ID, but does that volume exist?
        try:
            volume_response = ec2.describe_volumes(VolumeIds=[volume_id])
            volumes = volume_response['Volumes']

            # Volume exists — is it attached to a running EC2 instance?
            if not volumes[0]['Attachments']:
                ec2.delete_snapshot(SnapshotId=snapshot_id)
                print(f"Deleted snapshot {snapshot_id} — volume {volume_id} not attached to any instance")

        except ec2.exceptions.ClientError as e:
            if e.response['Error']['Code'] == 'InvalidVolume.NotFound':
                # Volume was deleted — snapshot is stale
                ec2.delete_snapshot(SnapshotId=snapshot_id)
                print(f"Deleted snapshot {snapshot_id} — volume {volume_id} no longer exists")
