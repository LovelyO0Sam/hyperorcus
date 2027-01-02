
void FUN_23003314(void)

{
  undefined4 extraout_r1;
  undefined4 in_r3;
  
  FUN_230031e0();
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_23003334 + 0x184) = 0x100;
  (*DAT_23006994)(0x28,extraout_r1,0x100,in_r3);
  return;
}

