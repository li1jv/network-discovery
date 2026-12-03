from domain.ip_address import IPAddress

private_ip = IPAddress.from_string("10.0.0.1")

assert private_ip.is_private
assert not private_ip.is_public

public_ip = IPAddress.from_string("93.184.216.34")

assert public_ip.is_public
assert not public_ip.is_private
