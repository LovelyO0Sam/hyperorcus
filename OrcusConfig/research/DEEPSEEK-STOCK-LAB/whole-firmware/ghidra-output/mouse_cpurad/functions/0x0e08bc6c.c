
void FUN_0e08bc6c(void)

{
  int iVar1;
  undefined8 uVar2;
  
  thunk_FUN_0e075800(0x28);
  thunk_FUN_0e075800(0x2c);
  iVar1 = DAT_0e08bcc8;
  *(undefined4 *)(DAT_0e08bcc8 + 4) = 1;
  *(undefined4 *)(iVar1 + 0xc) = 1;
  uVar2 = FUN_0e08baf8();
  iVar1 = (int)((ulonglong)uVar2 >> 0x20);
  *(undefined4 *)(iVar1 + 0x54c) = 0;
  *(undefined4 *)(iVar1 + 0x548) = 0;
  *(undefined4 *)(iVar1 + 0x544) = 0;
  *(undefined4 *)(iVar1 + 0x540) = 0;
  *(undefined4 *)(iVar1 + 0x550) = 0;
  *(undefined4 *)(iVar1 + 0x554) = 0;
  *(undefined4 *)(iVar1 + 0x558) = 0;
  *(int *)(DAT_0e08bccc + 0x10) = (int)uVar2;
  FUN_0e088994();
  FUN_0e08baf8();
  iVar1 = DAT_0e08bcd0;
  DataSynchronizationBarrier(0xf);
  *(undefined4 *)(DAT_0e08bcd0 + 0x184) = 0x100;
  *(undefined4 *)(iVar1 + 0x184) = 0x1000;
  return;
}

