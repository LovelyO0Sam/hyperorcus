
void FUN_23003314(void)

{
  undefined4 extraout_r1;
  undefined4 in_r3;
  
  FUN_230031e0();
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_23003334 + 0x184) = 0x100;
                    /* WARNING: Could not recover jumptable at 0x23006890. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*DAT_23006894)(0x28,extraout_r1,0x100,in_r3);
  return;
}

