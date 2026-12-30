# elfcrc.py elf: PCSX2 game CRC (XOR of all 32-bit words of the ELF) plus load segments
import sys,struct
d=open(sys.argv[1],'rb').read()
c=0
for i in range(0,len(d)//4*4,4): c^=struct.unpack_from('<I',d,i)[0]
print('CRC %08X'%c)
e,phoff,=struct.unpack_from('<I',d,0x18)[0],struct.unpack_from('<I',d,0x1C)[0]
n=struct.unpack_from('<H',d,0x2C)[0]
print('entry %08X'%e)
for i in range(n):
    t,off,va,pa,fs,ms=struct.unpack_from('<6I',d,phoff+i*32)
    print('seg type %d off %X va %08X filesz %X memsz %X'%(t,off,va,fs,ms))
