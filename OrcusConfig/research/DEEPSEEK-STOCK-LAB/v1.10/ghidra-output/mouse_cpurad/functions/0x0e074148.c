
void FUN_0e074148(undefined1 *param_1,undefined4 param_2,undefined4 param_3)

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
    FUN_0e073fc8(param_1[1],(int)(char)param_1[4],param_1[5]);
    return;
  case 1:
    FUN_0e073e48(param_1[1],(int)(char)param_1[4],param_1[6],param_1[5],*(undefined4 *)(param_1 + 8)
                 ,param_2);
    break;
  case 2:
    FUN_0e07401c(param_1[1],param_1[5],param_1[4],*(undefined4 *)(param_1 + 8));
    return;
  case 3:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[5];
    goto LAB_0e07419e;
  case 4:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[4];
    goto LAB_0e07419e;
  case 5:
    uVar9 = (uint)(byte)param_1[1];
    uVar2 = param_1[5];
    uVar10 = *(uint *)(param_1 + 8);
    cVar3 = param_1[4];
    uVar1 = param_1[6];
    FUN_0e073a64();
    FUN_0e073dc4(uVar9,uVar2);
    iVar8 = DAT_0e07429c;
    *(uint *)(DAT_0e07429c + 0x500) = uVar9;
    *(uint *)(iVar8 + 0x400) = *(uint *)(iVar8 + 0x400) | 0x80001;
    FUN_0e073b58((int)cVar3);
    FUN_0e073e18(uVar9,uVar1);
    iVar11 = (uint)*DAT_0e0742a0 * (uint)*(byte *)(DAT_0e0742a4 + uVar9);
    FUN_0e07c018(DAT_0e0742a8);
    FUN_0e073f50(0);
    iVar8 = DAT_0e0742ac;
    *(undefined4 *)(DAT_0e0742ac + 0x200) = 0;
    *(undefined4 *)(iVar8 + 0x308) = 0xffffffff;
    uVar7 = FUN_0e07c034(DAT_0e0742a8,(iVar11 * (100 - uVar10)) / uVar10 + iVar11);
    FUN_0e08521a(DAT_0e0742a8,1,uVar7,2,0);
    pbVar6 = DAT_0e0742b4;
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
    *DAT_0e0742b0 = 1;
    iVar8 = FUN_0e07c8b8(*pbVar6);
    if (iVar8 != 0) {
      FUN_0e0852b2(1 << *pbVar6);
    }
    FUN_0e073eac();
    FUN_0e07c530(*pbVar6,DAT_0e0742b8,DAT_0e07429c);
    *DAT_0e0742bc = *DAT_0e0742bc | 0x100;
    FUN_0e08528e(1 << (uint)*pbVar6);
    bVar4 = (bool)isCurrentModePrivileged();
    if (bVar4) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
    break;
  case 6:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[6];
LAB_0e07419e:
    *DAT_0e073c88 = (char)uVar9;
    uVar13 = uVar10;
    FUN_0e07c018(DAT_0e073c8c);
    iVar8 = DAT_0e073c90;
    if (uVar10 < 10) {
      uVar10 = 10;
    }
    *(undefined4 *)(DAT_0e073c90 + 0x200) = 0;
    *(undefined4 *)(iVar8 + 0x308) = 0xffffffff;
    lVar5 = (ulonglong)uVar10 * 0x7a12 + 999;
    uVar12 = FUN_0e0682a8((int)lVar5,(int)((ulonglong)lVar5 >> 0x20),1000,0,uVar9,uVar13,param_3);
    FUN_0e07e998(DAT_0e073c94,(int)((ulonglong)uVar12 >> 0x20),0x20,0,uVar12);
    return;
  }
  return;
}

