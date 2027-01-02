
void FUN_0e08bc2c(void)

{
  undefined4 extraout_r1;
  undefined4 in_r3;
  
  FUN_0e08baf8();
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_0e08bc4c + 0x184) = 0x100;
  (*DAT_0e08f2ac)(0x28,extraout_r1,0x100,in_r3);
  return;
}

