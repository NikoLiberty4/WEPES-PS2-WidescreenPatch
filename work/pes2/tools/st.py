import struct,sys
def load(d):
    m=open(d+'/eeMemory.bin','rb').read()
    s=open(d+'/PCSX2 Internal Structures.dat','rb').read(); i=s.find(b'cpuRegs')+32
    gp=struct.unpack_from('<I',s,i+28*16)[0]
    return m,gp
