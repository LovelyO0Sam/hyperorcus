
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int switchD_0e078e40::caseD_8(void)

{
  byte bVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined4 uVar5;
  undefined4 extraout_r1_00;
  undefined4 extraout_r1_01;
  uint uVar6;
  int iVar7;
  int *piVar8;
  uint uVar9;
  int iVar10;
  int *piVar11;
  int unaff_r4;
  int *unaff_r6;
  undefined8 uVar12;
  undefined4 uStack00000008;
  undefined1 in_stack_0000000c;
  
  bVar1 = *(byte *)((int)unaff_r6 + 0x11);
  if (unaff_r4 == 1) {
    switch(bVar1) {
    case 0:
    case 1:
    case 2:
    case 3:
    case 4:
    case 5:
    case 6:
    case 7:
    case 8:
      piVar8 = (int *)*unaff_r6;
      if ((piVar8 == (int *)0x0) || (0x7f < *piVar8 - 1U)) goto LAB_0e078e6c;
      uStack00000008 = CONCAT22((short)*piVar8 * 0x10 + -1,(ushort)bVar1);
      *(undefined1 *)(DAT_0e078fe4 + 0x26) = 1;
      in_stack_0000000c = 1;
      iVar3 = FUN_0e07b998();
      goto LAB_0e078ed4;
    }
  }
  else if (bVar1 == 0) {
LAB_0e078e6c:
    *(undefined1 *)(DAT_0e078fe4 + 0x26) = 0;
    iVar3 = FUN_0e07b938();
LAB_0e078ed4:
    puVar2 = DAT_0e078fe4;
    if (iVar3 == _DAT_0e078fec) {
      uVar6 = unaff_r4 * 2;
      if (*unaff_r6 == 0) {
        uVar9 = uVar6;
      }
      else {
        uVar9 = *(ushort *)(*unaff_r6 + 0xc) * uVar6 + uVar6;
      }
      if ((uint)unaff_r6[3] < uVar9) {
        iVar3 = -0xc;
        goto LAB_0e078e04;
      }
      *(char *)((int)DAT_0e078fe4 + 0x51) = (char)unaff_r4;
      iVar3 = unaff_r6[2];
      puVar2[0x16] = iVar3;
      if (*(char *)(puVar2 + 0x26) != '\0') {
        uVar6 = ((uint)*(ushort *)(*unaff_r6 + 0xc) * unaff_r4 + unaff_r4) * 2;
      }
      iVar3 = FUN_0e081534(puVar2[0x15],iVar3,uVar6,&uStack00000008);
      if (iVar3 != 0) goto LAB_0e078e04;
      iVar3 = FUN_0e07ba4c(uStack00000008);
      piVar8 = _DAT_0e078ff0;
      if (iVar3 != _DAT_0e078fec) goto switchD_0e078e8e_default;
      iVar4 = unaff_r6[1];
      iVar7 = unaff_r6[2];
      iVar10 = unaff_r6[3];
      *_DAT_0e078ff0 = *unaff_r6;
      piVar8[1] = iVar4;
      piVar8[2] = iVar7;
      piVar8[3] = iVar10;
      piVar8[4] = unaff_r6[4];
      puVar2[9] = 0;
      piVar11 = (int *)*unaff_r6;
      if (piVar11 == (int *)0x0) {
LAB_0e078fd4:
        FUN_0e078bdc();
        uVar5 = extraout_r1_01;
      }
      else {
        iVar4 = piVar11[1];
        iVar7 = piVar11[2];
        iVar10 = piVar11[3];
        piVar8[5] = *piVar11;
        piVar8[6] = iVar4;
        piVar8[7] = iVar7;
        piVar8[8] = iVar10;
        puVar2[10] = piVar8 + 5;
        *(undefined2 *)(puVar2 + 0x13) = 0;
        if (puVar2[0xf] == 0) goto LAB_0e078fd4;
        *puVar2 = 0;
        if (*(char *)(puVar2 + 0x26) == '\0') {
          FUN_0e07e960(piVar8 + 0xe,iVar4,0,0);
          uVar5 = extraout_r1;
        }
        else {
          uVar12 = FUN_0e07badc();
          uVar5 = (undefined4)((ulonglong)uVar12 >> 0x20);
          if ((int)uVar12 != iVar3) {
            puVar2[9] = 0xfffffffb;
            thunk_FUN_0e07d750(piVar8 + -5);
            uVar5 = extraout_r1_00;
          }
        }
      }
      iVar3 = FUN_0e07d7b8(_DAT_0e078ff4,uVar5,0xffffffff,0xffffffff);
      if (iVar3 != 0) {
        puVar2[9] = iVar3;
      }
      iVar3 = puVar2[9];
      goto LAB_0e078e04;
    }
  }
switchD_0e078e8e_default:
  iVar3 = -0x16;
LAB_0e078e04:
  thunk_FUN_0e07d750(DAT_0e078fe0);
  return iVar3;
}

