
/* WARNING: Type propagation algorithm not settling */

uint FUN_0e0749dc(uint param_1)

{
  ushort uVar1;
  uint uVar2;
  uint uVar3;
  undefined4 uVar4;
  code *pcVar5;
  int *piVar6;
  int iVar7;
  bool bVar8;
  short local_9a;
  undefined4 local_98 [32];
  
  piVar6 = (int *)(param_1 + 0x14);
  iVar7 = *piVar6;
  uVar2 = param_1;
  switch(iVar7) {
  case 1:
  case 5:
  case 6:
    uVar2 = FUN_0e08103e(*(undefined4 *)(param_1 - 0x24),0);
    if (uVar2 - 1 < 0x80) {
      uVar3 = FUN_0e08103e(*(undefined4 *)(param_1 - 0x24),local_98,0x80);
      if (iVar7 == 6) goto LAB_0e074b78;
      if (iVar7 != 1) goto LAB_0e074baa;
      if (uVar3 < 0xd) {
        return uVar3;
      }
      uVar2 = FUN_0e08865a(DAT_0e074bd8,local_98,0xd);
      if (uVar2 != 0) {
        return uVar2;
      }
      if ((code *)**(undefined4 **)(param_1 - 0xc) != (code *)0x0) {
        (*(code *)**(undefined4 **)(param_1 - 0xc))(*(undefined4 *)(param_1 - 8));
      }
      FUN_0e080d1e(piVar6,5);
      iVar7 = FUN_0e08103e(*(undefined4 *)(param_1 - 0x24),0);
      bVar8 = iVar7 != 0;
      uVar2 = FUN_0e080d2e(*(undefined4 *)(param_1 - 4));
    }
    else {
      if (iVar7 != 6) {
        return uVar2;
      }
      uVar3 = 0;
LAB_0e074b78:
      uVar1 = FUN_0e08112a(*(undefined4 *)(param_1 - 0x28));
      if ((uint)uVar1 != (uint)*(ushort *)(param_1 + 0x10)) {
        uVar2 = FUN_0e080d1e(piVar6,4);
        pcVar5 = *(code **)(*(int *)(param_1 - 0xc) + 4);
        if (pcVar5 == (code *)0x0) {
          return uVar2;
        }
        uVar2 = (*pcVar5)(*(undefined4 *)(param_1 - 8));
        return uVar2;
      }
      if (0x7f < uVar2 - 1) {
        return (uint)uVar1;
      }
LAB_0e074baa:
      pcVar5 = *(code **)(*(int *)(param_1 - 0xc) + 8);
      if (pcVar5 != (code *)0x0) {
        (*pcVar5)(local_98,uVar3,*(undefined4 *)(param_1 - 8));
      }
      uVar2 = FUN_0e08103e(*(undefined4 *)(param_1 - 0x24),0);
      bVar8 = false;
      if (uVar2 != 0) {
        bVar8 = true;
      }
    }
    if (!bVar8) {
      return uVar2;
    }
    goto LAB_0e074a58;
  case 2:
switchD_0e0749f2_caseD_2:
    uVar2 = FUN_0e08112a(*(undefined4 *)(param_1 - 0x28));
    uVar3 = uVar2 & 0xffff;
    if (uVar3 == *(ushort *)(param_1 + 0x10)) {
      uVar1 = *(ushort *)(param_1 + 0x12);
joined_r0x0e074aec:
      if ((uVar2 >> 0x10 != (uint)uVar1) || (uVar3 == 0)) {
switchD_0e0749f2_caseD_4:
        return uVar2;
      }
    }
    else {
      if (uVar3 == 0) {
        uVar1 = *(ushort *)(param_1 + 0x12);
        uVar3 = (uint)*(ushort *)(param_1 + 0x10);
        goto joined_r0x0e074aec;
      }
      iVar7 = FUN_0e080e86(*(undefined4 *)(param_1 - 0x28));
      if (iVar7 < 0) {
        pcVar5 = *(code **)(*(int *)(param_1 - 0xc) + 0xc);
        if (pcVar5 != (code *)0x0) {
          (*pcVar5)(DAT_0e074bdc,*(undefined4 *)(param_1 - 8));
        }
        uVar2 = FUN_0e080d1e(piVar6,4);
        return uVar2;
      }
      uVar4 = *(undefined4 *)(param_1 - 0x24);
      *(short *)(param_1 + 0x10) = (short)uVar2;
      FUN_0e081140(uVar4,(uint)*(ushort *)(param_1 + 0x12) | uVar2 << 0x10);
      if ((uVar2 >> 0x10 != (uint)*(ushort *)(param_1 + 0x12)) || (*(short *)(param_1 + 0x10) == 0))
      {
        uVar2 = FUN_0e080d2e(*(undefined4 *)(param_1 - 4));
        return uVar2;
      }
    }
    FUN_0e080d1e(piVar6,6);
    if ((code *)**(undefined4 **)(param_1 - 0xc) != (code *)0x0) {
      (*(code *)**(undefined4 **)(param_1 - 0xc))(*(undefined4 *)(param_1 - 8));
    }
    break;
  case 3:
    iVar7 = FUN_0e080fcc(*(undefined4 *)(param_1 - 0x24),local_98,&local_9a);
    if (((iVar7 != 0) || (local_9a != 0xd)) ||
       (iVar7 = FUN_0e08865a(local_98[0],DAT_0e074bd8), iVar7 != 0)) goto switchD_0e0749f2_caseD_2;
    iVar7 = FUN_0e0749a0(param_1 - 0x28);
    if (iVar7 < 0) {
      pcVar5 = *(code **)(*(int *)(param_1 - 0xc) + 0xc);
      if (pcVar5 != (code *)0x0) {
        (*pcVar5)(DAT_0e074bdc,*(undefined4 *)(param_1 - 8));
      }
      uVar2 = FUN_0e080d1e(piVar6,0);
      return uVar2;
    }
    FUN_0e080d1e(piVar6,1);
    break;
  default:
    goto switchD_0e0749f2_caseD_4;
  }
  FUN_0e080d2e(*(undefined4 *)(param_1 - 4));
LAB_0e074a58:
  uVar2 = FUN_0e08592e(DAT_0e074be0,param_1);
  if (0 < (int)uVar2) {
    uVar4 = 0;
    bVar8 = (bool)isCurrentModePrivileged();
    if (bVar8) {
      uVar4 = getBasePriority();
    }
    bVar8 = (bool)isCurrentModePrivileged();
    if ((bVar8) && (uVar3 = getBasePriority(), uVar3 == 0 || 0x60 < uVar3)) {
      setBasePriority(0x60);
    }
    InstructionSynchronizationBarrier(0xf);
    FUN_0e07e0f8(uVar4);
  }
  return uVar2;
}

