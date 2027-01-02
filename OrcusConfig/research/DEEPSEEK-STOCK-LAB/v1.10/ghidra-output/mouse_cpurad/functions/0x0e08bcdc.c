
void FUN_0e08bcdc(void)

{
  int iVar1;
  
  iVar1 = DAT_0e08bd14;
  *(undefined4 *)(DAT_0e08bd14 + 0x200) = 0;
  *(undefined4 *)(iVar1 + 0x20c) = 0;
  *(undefined4 *)(iVar1 + 0x214) = 0;
  *(undefined4 *)(iVar1 + 0x218) = 0;
  *(undefined4 *)(iVar1 + 0x21c) = 0;
  *(undefined4 *)(iVar1 + 0x220) = 0;
  *(undefined4 *)(iVar1 + 0x204) = 0;
  *(undefined4 *)(iVar1 + 0x208) = 0;
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_0e08bd18 + 0x184) = 0x1000;
                    /* WARNING: Could not recover jumptable at 0x0e08f298. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*DAT_0e08f29c)(0x2c);
  return;
}

