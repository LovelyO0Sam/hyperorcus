
void FUN_230032d4(void)

{
  int iVar1;
  
  iVar1 = DAT_2300330c;
  *(undefined4 *)(DAT_2300330c + 0x200) = 0;
  *(undefined4 *)(iVar1 + 0x20c) = 0;
  *(undefined4 *)(iVar1 + 0x214) = 0;
  *(undefined4 *)(iVar1 + 0x218) = 0;
  *(undefined4 *)(iVar1 + 0x21c) = 0;
  *(undefined4 *)(iVar1 + 0x220) = 0;
  *(undefined4 *)(iVar1 + 0x204) = 0;
  *(undefined4 *)(iVar1 + 0x208) = 0;
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_23003310 + 0x184) = 0x1000;
                    /* WARNING: Could not recover jumptable at 0x23006890. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*DAT_23006894)(0x2c);
  return;
}

