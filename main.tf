module "ec2_instance" {
  source = "./modules/ec2-instance"

  instance_name = var.instance_name
  instance_type = var.instance_type
  volume_size   = var.volume_size
  ami_id        = var.ami_id
  key_name      = var.key_name
}
