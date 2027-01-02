
void FUN_0e0677c0(void)

{
  undefined4 extraout_r2;
  undefined4 in_r3;
  undefined8 uVar1;
  
  if (*(code **)(DAT_0e0677e0 + 0x28) != (code *)0x0) {
    (**(code **)(DAT_0e0677e0 + 0x28))();
  }
  uVar1 = thunk_FUN_0e085910(DAT_0e0677e4);
  if ((int)uVar1 < 1) {
    return;
  }
  thunk_FUN_0e0859ba(DAT_0e0677e4,(int)((ulonglong)uVar1 >> 0x20),extraout_r2,in_r3);
  return;
}

