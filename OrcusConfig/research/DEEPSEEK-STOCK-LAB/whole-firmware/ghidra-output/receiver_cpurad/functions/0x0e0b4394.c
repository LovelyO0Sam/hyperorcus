
void FUN_0e0b4394(undefined1 *param_1,undefined4 param_2,undefined4 param_3)

{
  undefined1 uVar1;
  undefined1 uVar2;
  char cVar3;
  bool bVar4;
  longlong lVar5;
  byte *pbVar6;
  undefined4 uVar7;
  int iVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  undefined8 uVar12;
  uint uVar13;
  
  switch(*param_1) {
  case 0:
    FUN_0e0b4214(param_1[1],(int)(char)param_1[4],param_1[5]);
    return;
  case 1:
    FUN_0e0b4094(param_1[1],(int)(char)param_1[4],param_1[6],param_1[5],*(undefined4 *)(param_1 + 8)
                 ,param_2);
    break;
  case 2:
    FUN_0e0b4268(param_1[1],param_1[5],param_1[4],*(undefined4 *)(param_1 + 8));
    return;
  case 3:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[5];
    goto LAB_0e0b43ea;
  case 4:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[4];
    goto LAB_0e0b43ea;
  case 5:
    uVar9 = (uint)(byte)param_1[1];
    uVar2 = param_1[5];
    uVar10 = *(uint *)(param_1 + 8);
    cVar3 = param_1[4];
    uVar1 = param_1[6];
    FUN_0e0b3cb0();
    FUN_0e0b4010(uVar9,uVar2);
    iVar8 = DAT_0e0b44e8;
    *(uint *)(DAT_0e0b44e8 + 0x500) = uVar9;
    *(uint *)(iVar8 + 0x400) = *(uint *)(iVar8 + 0x400) | 0x80001;
    FUN_0e0b3da4((int)cVar3);
    FUN_0e0b4064(uVar9,uVar1);
    iVar11 = (uint)*DAT_0e0b44ec * (uint)*(byte *)(DAT_0e0b44f0 + uVar9);
    FUN_0e0ba1e0(DAT_0e0b44f4);
    FUN_0e0b419c(0);
    iVar8 = DAT_0e0b44f8;
    *(undefined4 *)(DAT_0e0b44f8 + 0x200) = 0;
    *(undefined4 *)(iVar8 + 0x308) = 0xffffffff;
    uVar7 = FUN_0e0ba1fc(DAT_0e0b44f4,(iVar11 * (100 - uVar10)) / uVar10 + iVar11);
    FUN_0e0c1ce0(DAT_0e0b44f4,1,uVar7,2,0);
    pbVar6 = DAT_0e0b4500;
    uVar7 = 0;
    bVar4 = (bool)isCurrentModePrivileged();
    if (bVar4) {
      uVar7 = getBasePriority();
    }
    bVar4 = (bool)isCurrentModePrivileged();
    if ((bVar4) && (uVar9 = getBasePriority(), uVar9 == 0 || 0x60 < uVar9)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    *DAT_0e0b44fc = 1;
    iVar8 = FUN_0e0baa4c(*pbVar6);
    if (iVar8 != 0) {
      FUN_0e0c1d78(1 << *pbVar6);
    }
    FUN_0e0b40f8();
    FUN_0e0ba6f8(*pbVar6,DAT_0e0b4504,DAT_0e0b44e8);
    *DAT_0e0b4508 = *DAT_0e0b4508 | 0x100;
    FUN_0e0c1d54(1 << (uint)*pbVar6);
    bVar4 = (bool)isCurrentModePrivileged();
    if (bVar4) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
    break;
  case 6:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[6];
LAB_0e0b43ea:
    *DAT_0e0b3ed4 = (char)uVar9;
    uVar13 = uVar10;
    FUN_0e0ba1e0(DAT_0e0b3ed8);
    iVar8 = DAT_0e0b3edc;
    if (uVar10 < 10) {
      uVar10 = 10;
    }
    *(undefined4 *)(DAT_0e0b3edc + 0x200) = 0;
    *(undefined4 *)(iVar8 + 0x308) = 0xffffffff;
    lVar5 = (ulonglong)uVar10 * 0x7a12 + 999;
    uVar12 = FUN_0e0b2170((int)lVar5,(int)((ulonglong)lVar5 >> 0x20),1000,0,uVar9,uVar13,param_3);
    FUN_0e0bc8f0(DAT_0e0b3ee0,(int)((ulonglong)uVar12 >> 0x20),0x20,0,uVar12);
    return;
  }
  return;
}

