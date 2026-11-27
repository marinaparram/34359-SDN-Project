#!/usr/bin/python

from mininet.topo import Topo
from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.link import TCLink
from mininet.util import dumpNodeConnections
from mininet.util import dumpNetConnections
from mininet.log import setLogLevel
from mininet.cli import CLI
from mininet.node import RemoteController

from mininet.node import Node




'''
Topology tree

                          s1
            /         /        \         \
          s2        s3          s4         s5
         /  \      /  \        /  \       /  \
        h1  h2    h3  h4      h5  h6     h7  h8

'''



class TreeTopo(Topo):
      
    def __init__(self, **opts):
        Topo.__init__(self, **opts)

        switches=[]
        hosts = []

        for i in range(5):
            switches.append(self.addSwitch('s'+str(i + 1), cls = OVSSwitch, protocols='OpenFlow13'))
            
        for i in range(8):
            hosts.append(self.addHost('h'+str(i+1)))

        self.addLink(switches[0], switches[1], bw=100, max_queue_size=1000)    # s1-eth1 <-> s2-eth1
        self.addLink(switches[0], switches[2], bw=100, max_queue_size=1000)    # s1-eth2 <-> s3-eth1
        self.addLink(switches[0], switches[3], bw=100, max_queue_size=1000)    # s1-eth3 <-> s4-eth1
        self.addLink(switches[0], switches[4], bw=100, max_queue_size=1000)    # s1-eth4 <-> s5-eth1
 
        self.addLink(switches[1], hosts[0], bw=100, max_queue_size=1000)       # s2-eth2 <-> h1
        self.addLink(switches[1], hosts[1], bw=100, max_queue_size=1000)       # s2-eth3 <-> h2
        self.addLink(switches[2], hosts[2], bw=100, max_queue_size=1000)       # s3-eth2 <-> h3
        self.addLink(switches[2], hosts[3], bw=100, max_queue_size=1000)       # s3-eth3 <-> h4
        self.addLink(switches[3], hosts[4], bw=100, max_queue_size=1000)       # s4-eth2 <-> h5
        self.addLink(switches[3], hosts[5], bw=100, max_queue_size=1000)       # s4-eth3 <-> h6
        self.addLink(switches[4], hosts[6], bw=100, max_queue_size=1000)       # s5-eth2 <-> h7
        self.addLink(switches[4], hosts[7], bw=100, max_queue_size=1000)       # s5-eth3 <-> h8


topos = { 'treetopo': ( lambda: TreeTopo() ) }  # this makes it possible to run the mininet with the parameter "--topo treetopo"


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
    topo = TreeTopo()

    net = Mininet(topo=topo,controller=None,link=TCLink, listenPort=6634)
   
    c0 = ONOSController()
    net.addController(c0)   

    for i in range(1, 9):
        net.get('h'+str(i)).setMAC("00:00:00:00:00:%02X" % i, intf='h'+str(i)+'-eth0')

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