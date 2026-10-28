#!/usr/bin/python

from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.node import CPULimitedHost
from mininet.link import TCLink
from mininet.util import dumpNodeConnections
from mininet.util import dumpNetConnections
from mininet.log import setLogLevel
from mininet.cli import CLI
from mininet.node import RemoteController

from mininet.node import Node




'''
Topology
Based on the firewall topology from Lecture 3, extended to be the topology of the figure 

The portal lives in the root namespace, so the web application (Flask) running in a normal terminal
can receive HTTP requests from h1..h4 && call the ONOS REST API on localhost:8181.

                    s2
                  /    \
        h1 ---- s1      s3 ---- h3
        h2 ----/  \
                   s4 ---- h4

'''


PORTAL_IP  = '10.0.0.100/24'        # IP of the portal (web server)
PORTAL_MAC = '00:00:00:00:01:00'    # Fixed MAC for the portal


class MyTopo(Topo):
      
    def __init__(self, **opts):
        Topo.__init__(self, **opts)

        switches=[]
        hosts = []

        for i in range(4):
            #switches.append(self.addSwitch('s'+str(i + 1)))
            switches.append(self.addSwitch('s'+str(i + 1), cls = OVSSwitch, protocols='OpenFlow13'))
            
        for i in range(4):
            hosts.append(self.addHost('h'+str(i+1)))

        self.addLink(switches[0], switches[1], bw=100, max_queue_size=1000)    # s1-eth1 <-> s2-eth1
        self.addLink(switches[1], switches[2], bw=100, max_queue_size=1000)    # s2-eth2 <-> s3-eth1
        self.addLink(switches[0], switches[3], bw=100, max_queue_size=1000)    # s1-eth2 <-> s4-eth1
 
        self.addLink(switches[0], hosts[0], bw=100, max_queue_size=1000)       # s1-eth3 <-> h1
        self.addLink(switches[0], hosts[1], bw=100, max_queue_size=1000)       # s1-eth4 <-> h2
        self.addLink(switches[2], hosts[2], bw=100, max_queue_size=1000)       # s3-eth2 <-> h3
        self.addLink(switches[3], hosts[3], bw=100, max_queue_size=1000)       # s4-eth2 <-> h4


topos = { 'mytopo': ( lambda: MyTopo() ) }  # this makes it possible to run the mininet with the parameter "--topo mytopo"


class ONOSController (RemoteController):

    def __init__ (self):
        RemoteController.__init__(self,'ONOSController','127.0.0.1',6633)


controllers={'onos': ONOSController}   # this makes it possible to run mininet with the parameter "--controller onos"


def perfTest():
    '''
    This function runs only when executing the script with python: "sudo python auth_topo.py"
    If instead the script is executed like "sudo mn --custom auth_topo.py ...." then you can 
    only use the options added to "topos" and "controllers" list, by specifying parameters to the "sudo mn" command.
    '''
    topo = MyTopo()

    net = Mininet(topo=topo,controller=None,link=TCLink, listenPort=6634)
   
    c0 = ONOSController()
    net.addController(c0)   

   
    hosts = net.hosts
    hosts[0].setMAC("00:00:00:00:00:01", intf='h1-eth0')
    hosts[1].setMAC("00:00:00:00:00:02", intf='h2-eth0')
    hosts[2].setMAC("00:00:00:00:00:03", intf='h3-eth0')
    hosts[3].setMAC("00:00:00:00:00:04", intf='h4-eth0')

    switches = net.switches
    switches[0].setMAC("00:00:00:01:00:01", intf='s1-eth1')
    switches[0].setMAC("00:00:00:01:00:02", intf='s1-eth2')
    switches[0].setMAC("00:00:00:01:00:03", intf='s1-eth3')
    switches[0].setMAC("00:00:00:01:00:04", intf='s1-eth4')    
 
    switches[1].setMAC("00:00:00:02:00:01", intf='s2-eth1')
    switches[1].setMAC("00:00:00:02:00:02", intf='s2-eth2')    

    switches[2].setMAC("00:00:00:03:00:01", intf='s3-eth1')
    switches[2].setMAC("00:00:00:03:00:02", intf='s3-eth2')
 
    switches[3].setMAC("00:00:00:04:00:01", intf='s4-eth1')
    switches[3].setMAC("00:00:00:04:00:02", intf='s4-eth2')

    net.start()


    print("Dumping host connections")
    dumpNodeConnections(net.hosts)
    dumpNetConnections(net)
    CLI(net)
    net.stop()



if __name__ == '__main__':
    '''
    Whenever the script is executed with python instead of being a parameter to "sudo mn"
    this part is executed. So the perfTest() function is called.
    '''
    setLogLevel('info')
    perfTest()