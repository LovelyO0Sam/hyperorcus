
undefined4 FUN_0e0b8e60(void)

{
  int iVar1;
  
  iVar1 = DAT_0e0b8e80;
  *(uint *)(DAT_0e0b8e80 + 0x4a0) = *(uint *)(DAT_0e0b8e80 + 0x4a0) & 0xf8000000;
  *(uint *)(iVar1 + 0x4a4) = *(uint *)(iVar1 + 0x4a4) & 0xffffffe0;
  return 0;
}

