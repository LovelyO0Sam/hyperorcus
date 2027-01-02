
void FUN_0e080716(void)

{
  short sVar1;
  short sVar2;
  int extraout_r1;
  undefined4 extraout_r2;
  undefined4 extraout_r3;
  int extraout_r3_00;
  int extraout_r3_01;
  undefined8 uVar3;
  
  sVar1 = FUN_0e0805fc();
  sVar2 = FUN_0e0805fc(extraout_r3,extraout_r2);
  *(short *)(extraout_r3_00 + extraout_r1 * 8 + 2) = (sVar1 + sVar2) * 2;
  uVar3 = FUN_0e0805fc(extraout_r3_00);
  *(short *)(extraout_r3_01 + ((int)((ulonglong)uVar3 >> 0x20) + (int)uVar3) * 8) = sVar1 + sVar2;
  return;
}

