
void FUN_0e08bbec(void)

{
  int iVar1;
  
  iVar1 = DAT_0e08bc24;
  *(undefined4 *)(DAT_0e08bc24 + 0x200) = 0;
  *(undefined4 *)(iVar1 + 0x20c) = 0;
  *(undefined4 *)(iVar1 + 0x214) = 0;
  *(undefined4 *)(iVar1 + 0x218) = 0;
  *(undefined4 *)(iVar1 + 0x21c) = 0;
  *(undefined4 *)(iVar1 + 0x220) = 0;
  *(undefined4 *)(iVar1 + 0x204) = 0;
  *(undefined4 *)(iVar1 + 0x208) = 0;
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_0e08bc28 + 0x184) = 0x1000;
  (*DAT_0e08f2ac)(0x2c);
  return;
}

