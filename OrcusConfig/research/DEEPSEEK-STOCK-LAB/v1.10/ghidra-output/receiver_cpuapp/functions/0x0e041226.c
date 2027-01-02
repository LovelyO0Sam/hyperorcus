
void FUN_0e041226(int param_1,uint param_2,undefined4 param_3,undefined4 param_4)

{
  undefined8 uVar1;
  uint local_c;
  undefined4 uStack_8;
  
  local_c = param_2;
  uStack_8 = param_3;
  if (param_1 == 0) {
    FUN_0e03b2ac(0,0,param_3,param_4,0);
    FUN_0e04120a(0x44);
    return;
  }
  if (param_1 == 1) {
    FUN_0e03b2ac(1,1,param_3,param_4,1);
    local_c = 0x44;
    uVar1 = FUN_0e03b28c(&local_c);
    *(int *)((int)uVar1 + 8) = (int)((ulonglong)uVar1 >> 0x20) << (local_c & 0xff);
  }
  return;
}

