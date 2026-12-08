from unittest.mock import Mock

from infrastructure.actions.inspect_host_network import InspectHostNetwork


def test_inspect_host_network():
    ip_a_runner = Mock()
    ip_a_runner.execute.return_value = """
    [{"ifindex":1,"ifname":"lo","flags":["LOOPBACK","UP","LOWER_UP"],"mtu":65536,"qdisc":"noqueue","operstate":"UNKNOWN","group":"default","txqlen":1000,"link_type":"loopback","address":"00:00:00:00:00:00","broadcast":"00:00:00:00:00:00","addr_info":[{"family":"inet","local":"127.0.0.1","prefixlen":8,"scope":"host","label":"lo","valid_life_time":4294967295,"preferred_life_time":4294967295},{"family":"inet6","local":"::1","prefixlen":128,"scope":"host","noprefixroute":true,"valid_life_time":4294967295,"preferred_life_time":4294967295}]},{"ifindex":2,"ifname":"enp193s0f3u2u2","flags":["NO-CARRIER","BROADCAST","MULTICAST","UP"],"mtu":1500,"qdisc":"fq_codel","operstate":"DOWN","group":"default","txqlen":1000,"link_type":"ether","address":"9c:bf:0d:00:70:fa","broadcast":"ff:ff:ff:ff:ff:ff","altnames":["enx9cbf0d0070fa"],"addr_info":[]},{"ifindex":3,"ifname":"wlp1s0","flags":["BROADCAST","MULTICAST","UP","LOWER_UP"],"mtu":1500,"qdisc":"noqueue","operstate":"UP","group":"default","txqlen":1000,"link_type":"ether","address":"6a:f4:f2:6c:35:14","broadcast":"ff:ff:ff:ff:ff:ff","permaddr":"fc:b0:de:18:1a:8b","altnames":["wlxfcb0de181a8b"],"addr_info":[{"family":"inet","local":"10.135.71.120","prefixlen":22,"broadcast":"10.135.71.255","scope":"global","dynamic":true,"noprefixroute":true,"label":"wlp1s0","valid_life_time":6065,"preferred_life_time":6065},{"family":"inet6","local":"fe80::28a4:b690:6328:efb1","prefixlen":64,"scope":"link","noprefixroute":true,"valid_life_time":4294967295,"preferred_life_time":4294967295}]}]
    """

    action = InspectHostNetwork("192.0.0.1", ip_a_runner)
    observation = action.run()
    assert len(observation.interfaces) == 1
    assert observation.host_ip_address == "192.0.0.1"

    assert observation.interfaces[0].adresses[0].ip_address == "10.135.71.120"
    assert observation.interfaces[0].adresses[0].prefix_length == 22
    assert observation.interfaces[0].adresses[0].broadcast == "10.135.71.255"
