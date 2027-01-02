
void FUN_0e08bd1c(void)

{
  undefined4 extraout_r1;
  undefined4 in_r3;
  
  FUN_0e08bbe8();
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_0e08bd3c + 0x184) = 0x100;
                    /* WARNING: Could not recover jumptable at 0x0e08f298. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*DAT_0e08f29c)(0x28,extraout_r1,0x100,in_r3);
  return;
}

