
void FUN_0e078c44(char *param_1,undefined4 param_2)

{
  char cVar1;
  ushort uVar2;
  int *piVar3;
  short *psVar4;
  int *piVar5;
  short *psVar6;
  int iVar7;
  uint uVar8;
  short *psVar9;
  uint uVar10;
  uint uVar11;
  undefined4 local_1c;
  
  piVar5 = DAT_0e078dcc;
  cVar1 = *param_1;
  local_1c = param_2;
  if (cVar1 == '\0') {
    uVar8 = (uint)*(byte *)((int)DAT_0e078dcc + 0x51);
    if ((char)DAT_0e078dcc[0x26] != '\0') {
      uVar8 = *(ushort *)(DAT_0e078dcc[10] + 0xc) * uVar8 + uVar8;
    }
    FUN_0e08160a(DAT_0e078dcc[0x15],DAT_0e078dcc[0x16],uVar8 << 1,*(undefined4 *)(param_1 + 4),
                 param_1);
    uVar8 = piVar5[0xb];
    uVar11 = (uint)*(byte *)(piVar5 + 0x14);
    if ((uVar11 & uVar8) != 0) {
      uVar10 = 1;
      uVar2 = *(ushort *)(param_1 + 8);
      psVar6 = (short *)piVar5[0x16];
      do {
        if ((uVar8 & 0xff & uVar10) != 0) {
          if ((char)piVar5[0x26] == '\0') {
            if (((uVar11 & uVar10) != 0) && (*psVar6 < 0)) {
              *psVar6 = 0;
            }
            psVar6 = psVar6 + 1;
          }
          else if ((uVar11 & uVar10) != 0) {
            psVar4 = psVar6;
            while (psVar9 = psVar4, psVar6 + uVar2 != psVar9) {
              psVar4 = psVar9 + 1;
              if (*psVar9 < 0) {
                *psVar9 = 0;
              }
            }
          }
        }
        uVar10 = (uVar10 & 0x7fff) << 1;
      } while (uVar10 <= uVar11);
    }
    *(undefined4 *)(DAT_0e078dd0 + 0x500) = 0;
    if (piVar5[10] != 0) {
      if ((code *)piVar5[0x10] == (code *)0x0) {
LAB_0e078d02:
        if (*(ushort *)(piVar5 + 0x12) <= *(ushort *)(piVar5 + 0x13)) {
LAB_0e078d90:
          if ((piVar5[0xf] != 0) && ((char)piVar5[0x26] == '\0')) {
            FUN_0e085db4(DAT_0e078de4);
          }
          goto LAB_0e078c8a;
        }
        *(ushort *)(piVar5 + 0x13) = *(ushort *)(piVar5 + 0x13) + 1;
        if ((char)piVar5[0x26] != '\0') goto LAB_0e078d6a;
        piVar5[0x16] = piVar5[0x16] + (uint)*(byte *)((int)piVar5 + 0x51) * 2;
      }
      else {
        iVar7 = (*(code *)piVar5[0x10])(DAT_0e078ddc,DAT_0e078dd8,(short)piVar5[0x13]);
        if (iVar7 != 1) {
          if (iVar7 != 2) goto LAB_0e078d02;
          goto LAB_0e078d90;
        }
        if ((char)piVar5[0x26] != '\0') goto LAB_0e078d6a;
      }
      iVar7 = FUN_0e0815a0(piVar5[0x15],piVar5[0x16],(uint)*(byte *)((int)piVar5 + 0x51) << 1,
                           &local_1c);
      piVar3 = DAT_0e078dd4;
      if (iVar7 != 0) {
        piVar5[9] = -5;
        FUN_0e0841b4(piVar3);
      }
      iVar7 = FUN_0e07ba84(local_1c,*(undefined1 *)((int)piVar5 + 0x51));
      piVar3 = DAT_0e078dd4;
      if (iVar7 != DAT_0e078de0) {
        piVar5[9] = -5;
        FUN_0e0841b4(piVar3);
      }
LAB_0e078d6a:
      if ((piVar5[0xf] == 0) || (iVar7 = *piVar5, *piVar5 = iVar7 + -1, 1 < iVar7)) {
        FUN_0e078c04();
        return;
      }
      return;
    }
  }
  else {
    if (cVar1 == '\x02') {
      iVar7 = FUN_0e07bb14();
      piVar5 = DAT_0e078dcc;
      if (iVar7 == DAT_0e078de0) {
        return;
      }
      DAT_0e078dcc[9] = -5;
      piVar5 = piVar5 + 5;
      goto LAB_0e078c8c;
    }
    if (cVar1 != '\x05') {
      return;
    }
  }
LAB_0e078c8a:
  piVar5 = DAT_0e078dd4;
LAB_0e078c8c:
  FUN_0e0841b4(piVar5);
  return;
}

