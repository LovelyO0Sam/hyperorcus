
void FUN_0e0b4f64(int param_1)

{
  ushort uVar1;
  short sVar2;
  uint uVar3;
  int iVar4;
  uint uVar5;
  code *pcVar6;
  int *piVar7;
  int iVar8;
  bool bVar9;
  short local_9a;
  undefined4 local_98 [32];
  
  piVar7 = (int *)(param_1 + 0x14);
  iVar8 = *piVar7;
  switch(iVar8) {
  case 1:
  case 5:
  case 6:
    iVar4 = FUN_0e0be488(*(undefined4 *)(param_1 + -0x24),0);
    if (iVar4 - 1U < 0x80) {
      uVar5 = FUN_0e0be488(*(undefined4 *)(param_1 + -0x24),local_98,0x80);
      if (iVar8 == 6) goto LAB_0e0b5100;
      if (iVar8 != 1) goto LAB_0e0b5132;
      if (uVar5 < 0xd) {
        return;
      }
      iVar8 = FUN_0e0c2824(DAT_0e0b5160,local_98,0xd);
      if (iVar8 != 0) {
        return;
      }
      if ((code *)**(undefined4 **)(param_1 + -0xc) != (code *)0x0) {
        (*(code *)**(undefined4 **)(param_1 + -0xc))(*(undefined4 *)(param_1 + -8));
      }
      FUN_0e0be168(piVar7,5);
      iVar8 = FUN_0e0be488(*(undefined4 *)(param_1 + -0x24),0);
      bVar9 = iVar8 != 0;
      FUN_0e0be178(*(undefined4 *)(param_1 + -4));
    }
    else {
      if (iVar8 != 6) {
        return;
      }
      uVar5 = 0;
LAB_0e0b5100:
      sVar2 = FUN_0e0be574(*(undefined4 *)(param_1 + -0x28));
      if (sVar2 != *(short *)(param_1 + 0x10)) {
        FUN_0e0be168(piVar7,4);
        pcVar6 = *(code **)(*(int *)(param_1 + -0xc) + 4);
        if (pcVar6 == (code *)0x0) {
          return;
        }
        (*pcVar6)(*(undefined4 *)(param_1 + -8));
        return;
      }
      if (0x7f < iVar4 - 1U) {
        return;
      }
LAB_0e0b5132:
      pcVar6 = *(code **)(*(int *)(param_1 + -0xc) + 8);
      if (pcVar6 != (code *)0x0) {
        (*pcVar6)(local_98,uVar5,*(undefined4 *)(param_1 + -8));
      }
      iVar8 = FUN_0e0be488(*(undefined4 *)(param_1 + -0x24),0);
      bVar9 = false;
      if (iVar8 != 0) {
        bVar9 = true;
      }
    }
    if (!bVar9) {
      return;
    }
    goto LAB_0e0b4fe0;
  case 2:
switchD_0e0b4f7a_caseD_2:
    uVar3 = FUN_0e0be574(*(undefined4 *)(param_1 + -0x28));
    uVar5 = uVar3 & 0xffff;
    if (uVar5 == *(ushort *)(param_1 + 0x10)) {
      uVar1 = *(ushort *)(param_1 + 0x12);
joined_r0x0e0b5074:
      if ((uVar3 >> 0x10 != (uint)uVar1) || (uVar5 == 0)) {
switchD_0e0b4f7a_caseD_4:
        return;
      }
    }
    else {
      if (uVar5 == 0) {
        uVar1 = *(ushort *)(param_1 + 0x12);
        uVar5 = (uint)*(ushort *)(param_1 + 0x10);
        goto joined_r0x0e0b5074;
      }
      iVar8 = FUN_0e0be2d0(*(undefined4 *)(param_1 + -0x28));
      if (iVar8 < 0) {
        pcVar6 = *(code **)(*(int *)(param_1 + -0xc) + 0xc);
        if (pcVar6 != (code *)0x0) {
          (*pcVar6)(DAT_0e0b5164,*(undefined4 *)(param_1 + -8));
        }
        FUN_0e0be168(piVar7,4);
        return;
      }
      *(short *)(param_1 + 0x10) = (short)uVar3;
      FUN_0e0be58a(*(undefined4 *)(param_1 + -0x24),
                   (uint)*(ushort *)(param_1 + 0x12) | uVar3 << 0x10);
      if ((uVar3 >> 0x10 != (uint)*(ushort *)(param_1 + 0x12)) || (*(short *)(param_1 + 0x10) == 0))
      {
        FUN_0e0be178(*(undefined4 *)(param_1 + -4));
        return;
      }
    }
    FUN_0e0be168(piVar7,6);
    if ((code *)**(undefined4 **)(param_1 + -0xc) != (code *)0x0) {
      (*(code *)**(undefined4 **)(param_1 + -0xc))(*(undefined4 *)(param_1 + -8));
    }
    break;
  case 3:
    iVar8 = FUN_0e0be416(*(undefined4 *)(param_1 + -0x24),local_98,&local_9a);
    if (((iVar8 != 0) || (local_9a != 0xd)) ||
       (iVar8 = FUN_0e0c2824(local_98[0],DAT_0e0b5160), iVar8 != 0)) goto switchD_0e0b4f7a_caseD_2;
    iVar8 = FUN_0e0b4f28(param_1 + -0x28);
    if (iVar8 < 0) {
      pcVar6 = *(code **)(*(int *)(param_1 + -0xc) + 0xc);
      if (pcVar6 != (code *)0x0) {
        (*pcVar6)(DAT_0e0b5164,*(undefined4 *)(param_1 + -8));
      }
      FUN_0e0be168(piVar7,0);
      return;
    }
    FUN_0e0be168(piVar7,1);
    break;
  default:
    goto switchD_0e0b4f7a_caseD_4;
  }
  FUN_0e0be178(*(undefined4 *)(param_1 + -4));
LAB_0e0b4fe0:
  FUN_0e0c22d8(DAT_0e0b5168,param_1);
  return;
}

