
void FUN_0e074120(undefined1 *param_1,undefined4 param_2,undefined4 param_3)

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
    FUN_0e073fa0(param_1[1],(int)(char)param_1[4],param_1[5]);
    return;
  case 1:
    FUN_0e073e20(param_1[1],(int)(char)param_1[4],param_1[6],param_1[5],*(undefined4 *)(param_1 + 8)
                 ,param_2);
    break;
  case 2:
    FUN_0e073ff4(param_1[1],param_1[5],param_1[4],*(undefined4 *)(param_1 + 8));
    return;
  case 3:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[5];
    goto LAB_0e074176;
  case 4:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[4];
    goto LAB_0e074176;
  case 5:
    uVar9 = (uint)(byte)param_1[1];
    uVar2 = param_1[5];
    uVar10 = *(uint *)(param_1 + 8);
    cVar3 = param_1[4];
    uVar1 = param_1[6];
    FUN_0e073a3c();
    FUN_0e073d9c(uVar9,uVar2);
    iVar8 = DAT_0e074274;
    *(uint *)(DAT_0e074274 + 0x500) = uVar9;
    *(uint *)(iVar8 + 0x400) = *(uint *)(iVar8 + 0x400) | 0x80001;
    FUN_0e073b30((int)cVar3);
    FUN_0e073df0(uVar9,uVar1);
    iVar11 = (uint)*DAT_0e074278 * (uint)*(byte *)(DAT_0e07427c + uVar9);
    FUN_0e07bfe0(DAT_0e074280);
    FUN_0e073f28(0);
    iVar8 = DAT_0e074284;
    *(undefined4 *)(DAT_0e074284 + 0x200) = 0;
    *(undefined4 *)(iVar8 + 0x308) = 0xffffffff;
    uVar7 = FUN_0e07bffc(DAT_0e074280,(iVar11 * (100 - uVar10)) / uVar10 + iVar11);
    FUN_0e0851ae(DAT_0e074280,1,uVar7,2,0);
    pbVar6 = DAT_0e07428c;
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
    *DAT_0e074288 = 1;
    iVar8 = FUN_0e07c880(*pbVar6);
    if (iVar8 != 0) {
      FUN_0e085246(1 << *pbVar6);
    }
    FUN_0e073e84();
    FUN_0e07c4f8(*pbVar6,DAT_0e074290,DAT_0e074274);
    *DAT_0e074294 = *DAT_0e074294 | 0x100;
    FUN_0e085222(1 << (uint)*pbVar6);
    bVar4 = (bool)isCurrentModePrivileged();
    if (bVar4) {
      setBasePriority(uVar7);
    }
    InstructionSynchronizationBarrier(0xf);
    break;
  case 6:
    uVar10 = *(uint *)(param_1 + 8);
    uVar9 = (uint)(byte)param_1[6];
LAB_0e074176:
    *DAT_0e073c60 = (char)uVar9;
    uVar13 = uVar10;
    FUN_0e07bfe0(DAT_0e073c64);
    iVar8 = DAT_0e073c68;
    if (uVar10 < 10) {
      uVar10 = 10;
    }
    *(undefined4 *)(DAT_0e073c68 + 0x200) = 0;
    *(undefined4 *)(iVar8 + 0x308) = 0xffffffff;
    lVar5 = (ulonglong)uVar10 * 0x7a12 + 999;
    uVar12 = FUN_0e0682a8((int)lVar5,(int)((ulonglong)lVar5 >> 0x20),1000,0,uVar9,uVar13,param_3);
    FUN_0e07e960(DAT_0e073c6c,(int)((ulonglong)uVar12 >> 0x20),0x20,0,uVar12);
    return;
  }
  return;
}

