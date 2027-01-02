
undefined4 FUN_0e06dc58(byte param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  bool bVar1;
  uint uVar2;
  char *pcVar3;
  undefined1 *puVar4;
  int *piVar5;
  undefined4 *puVar6;
  undefined4 uVar7;
  int iVar8;
  undefined4 extraout_r1;
  byte *pbVar9;
  undefined4 *puVar10;
  undefined8 uVar11;
  
  uVar11 = FUN_0e0804d4(DAT_0e06dcf0);
  pcVar3 = DAT_0e06dcf4;
  if (((((int)uVar11 == 0) || (*DAT_0e06dcf4 != '\0')) || ((int)((ulonglong)uVar11 >> 0x20) == 0))
     || (iVar8 = FUN_0e0804d4(DAT_0e06dcf8), iVar8 == 0)) {
    uVar7 = 0;
  }
  else {
    FUN_0e080496(7);
    FUN_0e0804da(DAT_0e06dcf8,0);
    puVar4 = DAT_0e06dcfc;
    uVar7 = 0;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      uVar7 = getBasePriority();
    }
    bVar1 = (bool)isCurrentModePrivileged();
    if ((bVar1) && (uVar2 = getBasePriority(), uVar2 == 0 || 0x60 < uVar2)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    *pcVar3 = '\x01';
    piVar5 = DAT_0e06dd00;
    *puVar4 = (char)param_2;
    pbVar9 = (byte *)*piVar5;
    *pbVar9 = param_1 & 0x7f;
    FUN_0e0886b6(*piVar5 + 1,extraout_r1,param_2,pbVar9,param_4);
    puVar10 = (undefined4 *)*DAT_0e06dd04;
    puVar10[0x1cf] = *piVar5;
    puVar6 = DAT_0e06dd08;
    puVar10[0x1d0] = param_2 + 1;
    puVar10[0x1c1] = *puVar6;
    puVar10[0x1c2] = param_2 + 1;
    puVar10[0x42] = 0;
    *puVar10 = 1;
    bVar1 = (bool)isCurrentModePrivileged();
    if (bVar1) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
    uVar7 = 1;
  }
  return uVar7;
}

