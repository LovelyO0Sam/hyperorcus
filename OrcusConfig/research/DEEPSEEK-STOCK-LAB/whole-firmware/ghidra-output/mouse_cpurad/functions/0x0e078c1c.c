
void FUN_0e078c1c(char *param_1,undefined4 param_2)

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
  
  piVar5 = DAT_0e078da4;
  cVar1 = *param_1;
  local_1c = param_2;
  if (cVar1 == '\0') {
    uVar8 = (uint)*(byte *)((int)DAT_0e078da4 + 0x51);
    if ((char)DAT_0e078da4[0x26] != '\0') {
      uVar8 = *(ushort *)(DAT_0e078da4[10] + 0xc) * uVar8 + uVar8;
    }
    FUN_0e08159e(DAT_0e078da4[0x15],DAT_0e078da4[0x16],uVar8 << 1,*(undefined4 *)(param_1 + 4),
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
    *(undefined4 *)(DAT_0e078da8 + 0x500) = 0;
    if (piVar5[10] != 0) {
      if ((code *)piVar5[0x10] == (code *)0x0) {
LAB_0e078cda:
        if (*(ushort *)(piVar5 + 0x12) <= *(ushort *)(piVar5 + 0x13)) {
LAB_0e078d68:
          if ((piVar5[0xf] != 0) && ((char)piVar5[0x26] == '\0')) {
            FUN_0e085d48(DAT_0e078dbc);
          }
          goto LAB_0e078c62;
        }
        *(ushort *)(piVar5 + 0x13) = *(ushort *)(piVar5 + 0x13) + 1;
        if ((char)piVar5[0x26] != '\0') goto LAB_0e078d42;
        piVar5[0x16] = piVar5[0x16] + (uint)*(byte *)((int)piVar5 + 0x51) * 2;
      }
      else {
        iVar7 = (*(code *)piVar5[0x10])(DAT_0e078db4,DAT_0e078db0,(short)piVar5[0x13]);
        if (iVar7 != 1) {
          if (iVar7 != 2) goto LAB_0e078cda;
          goto LAB_0e078d68;
        }
        if ((char)piVar5[0x26] != '\0') goto LAB_0e078d42;
      }
      iVar7 = FUN_0e081534(piVar5[0x15],piVar5[0x16],(uint)*(byte *)((int)piVar5 + 0x51) << 1,
                           &local_1c);
      piVar3 = DAT_0e078dac;
      if (iVar7 != 0) {
        piVar5[9] = -5;
        thunk_FUN_0e07d750(piVar3);
      }
      iVar7 = FUN_0e07ba4c(local_1c,*(undefined1 *)((int)piVar5 + 0x51));
      piVar3 = DAT_0e078dac;
      if (iVar7 != DAT_0e078db8) {
        piVar5[9] = -5;
        thunk_FUN_0e07d750(piVar3);
      }
LAB_0e078d42:
      if ((piVar5[0xf] == 0) || (iVar7 = *piVar5, *piVar5 = iVar7 + -1, 1 < iVar7)) {
        FUN_0e078bdc();
        return;
      }
      return;
    }
  }
  else {
    if (cVar1 == '\x02') {
      iVar7 = FUN_0e07badc();
      piVar5 = DAT_0e078da4;
      if (iVar7 == DAT_0e078db8) {
        return;
      }
      DAT_0e078da4[9] = -5;
      piVar5 = piVar5 + 5;
      goto LAB_0e078c64;
    }
    if (cVar1 != '\x05') {
      return;
    }
  }
LAB_0e078c62:
  piVar5 = DAT_0e078dac;
LAB_0e078c64:
  thunk_FUN_0e07d750(piVar5);
  return;
}

