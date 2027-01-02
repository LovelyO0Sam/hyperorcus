
void FUN_0e080742(undefined4 param_1,int param_2)

{
  short sVar1;
  short sVar2;
  short extraout_r1;
  int extraout_r2;
  int extraout_r3;
  int extraout_r3_00;
  undefined8 uVar3;
  
  sVar2 = FUN_0e0805fc();
  sVar1 = (short)extraout_r2 - extraout_r1;
  sVar2 = ((short)param_2 - (short)extraout_r2) + sVar2;
  *(short *)(extraout_r3 + param_2 * 8 + 2) = sVar1 * 2;
  *(short *)(extraout_r3 + extraout_r2 * 8 + 2) = sVar2 * 2;
  *(short *)(extraout_r3 + extraout_r2 * 8) = sVar1;
  uVar3 = FUN_0e0805fc(extraout_r3,extraout_r2);
  *(short *)(extraout_r3_00 + ((int)((ulonglong)uVar3 >> 0x20) + (int)uVar3) * 8) = sVar2;
  return;
}

