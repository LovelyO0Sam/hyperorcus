
void FUN_0e0b5550(void)

{
  int iVar1;
  
  iVar1 = DAT_0e0b556c;
  *(uint *)(DAT_0e0b556c + 0x14) = *(uint *)(DAT_0e0b556c + 0x14) | 0x10;
  *(uint *)(iVar1 + 0x14) = *(uint *)(iVar1 + 0x14) | 0x400;
  *(uint *)(iVar1 + 0x14) = *(uint *)(iVar1 + 0x14) & 0xfffffff7;
  return;
}

