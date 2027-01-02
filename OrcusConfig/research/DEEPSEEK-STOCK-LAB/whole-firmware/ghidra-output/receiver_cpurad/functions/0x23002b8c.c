
void FUN_23002b8c(void)

{
  char cVar1;
  int iVar2;
  int iVar3;
  ushort *puVar4;
  ushort *puVar5;
  ushort uVar6;
  int iVar7;
  uint uVar8;
  
  iVar2 = DAT_23002e48;
  iVar7 = DAT_23002e44;
  if (*(int *)(DAT_23002e44 + 0x20c) != 1) goto LAB_23002bda;
  *(undefined4 *)(DAT_23002e44 + 0x20c) = 0;
  iVar3 = DAT_23002e4c;
  cVar1 = *(char *)(iVar2 + 0x189);
  if (cVar1 == '\x01') {
    cVar1 = *(char *)(iVar2 + 8);
    *(undefined4 *)(DAT_23002e4c + 0x54) = 1;
    if (cVar1 == '\0') {
      if (*(uint *)(iVar3 + 0x554) < 0xd3) {
        iVar7 = 0xe7;
        goto LAB_23002bc4;
      }
    }
    else if (*(uint *)(iVar3 + 0x554) < 0x1cd) {
      iVar7 = 0x1e1;
LAB_23002bc4:
      *(int *)(iVar3 + 0x54c) = iVar7;
      *(int *)(iVar3 + 0x548) = *(int *)(iVar3 + 0x54c) + -0x14;
    }
  }
  else {
    if (cVar1 != '\x06') goto LAB_23002bda;
    uVar8 = *(uint *)(DAT_23002e4c + 0x540);
    *DAT_23002e54 = (short)uVar8;
    puVar5 = DAT_23002e5c;
    puVar4 = DAT_23002e58;
    if ((uVar8 & 0xffff) < (uint)*DAT_23002e58) {
      *(undefined4 *)(iVar3 + 0x54) = 1;
      if ((uVar8 & 0xffff) - 0x11 < 5) {
        if (*(uint *)(iVar3 + 0x554) < *puVar4 - 0x27) {
          uVar6 = *puVar4;
LAB_23002c44:
          iVar7 = uVar6 - 0x13;
          goto LAB_23002bc4;
        }
      }
      else if (*(uint *)(iVar3 + 0x554) < *DAT_23002e5c - 0x27) {
        uVar6 = *DAT_23002e5c;
        goto LAB_23002c44;
      }
    }
    else {
      uVar8 = uVar8 & 0xffff;
      if ((int)(uVar8 + 9) < (int)(*DAT_23002e5c - 0x14)) {
        *(undefined4 *)(iVar3 + 0x54) = 1;
        if (*(uint *)(iVar3 + 0x554) < (*puVar5 - uVar8) - 0x1e) {
          *(uint *)(iVar3 + 0x54c) = *puVar5 - uVar8;
          *(int *)(iVar3 + 0x548) = *(int *)(iVar3 + 0x54c) + -0x14;
          *DAT_23002e60 = 1;
        }
        else {
          *(undefined4 *)(iVar7 + 0x218) = 0;
          *(undefined4 *)(iVar7 + 0xc) = 1;
        }
      }
      else {
        *(uint *)(iVar3 + 0x54c) = (*DAT_23002e5c - uVar8) + (uint)*DAT_23002e58;
        *(int *)(iVar3 + 0x548) = *(int *)(iVar3 + 0x54c) + -0x14;
        *(undefined4 *)(iVar7 + 0x218) = 0;
        *(undefined4 *)(iVar7 + 0xc) = 1;
        thunk_FUN_0e0c1e18(2);
        *(undefined4 *)(iVar7 + 8) = 1;
      }
    }
  }
  *(undefined4 *)(DAT_23002e50 + 0x508) = 4;
LAB_23002bda:
  iVar7 = DAT_23002e48;
  if (*(int *)(DAT_23002e44 + 0x218) == 1) {
    *(undefined4 *)(DAT_23002e44 + 0x218) = 0;
    uVar8 = *(byte *)(iVar7 + 0x189) - 1;
    if (uVar8 < 6) {
                    /* WARNING: Could not recover jumptable at 0x23002bfa. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (*(code *)(&switchD_23002bfa::switchdataD_23002bfe +
                (&switchD_23002bfa::switchdataD_23002bfe)[uVar8]))();
      return;
    }
  }
  if (*(int *)(DAT_23002e44 + 0x214) == 1) {
    *(undefined4 *)(DAT_23002e44 + 0x214) = 0;
  }
  return;
}

