
void FUN_0e0b2ec4(void)

{
  byte bVar1;
  char cVar2;
  undefined2 uVar3;
  ushort uVar4;
  int *piVar5;
  byte *pbVar6;
  undefined1 uVar7;
  int iVar8;
  undefined4 *puVar9;
  undefined4 uVar10;
  undefined4 *puVar11;
  undefined4 uVar12;
  undefined4 *puVar13;
  undefined4 *puVar14;
  uint uVar15;
  uint extraout_r3;
  undefined4 uVar16;
  undefined4 *puVar17;
  undefined1 *puVar18;
  
  iVar8 = DAT_0e0b3104;
  puVar18 = DAT_0e0b30f8;
  bVar1 = DAT_0e0b30f8[5];
  if (0x8c < bVar1) {
    if (bVar1 == 0x9d) {
      puVar14 = (undefined4 *)(DAT_0e0b30f8 + 6);
      puVar11 = DAT_0e0b312c + 8;
      puVar9 = DAT_0e0b312c;
      do {
        uVar10 = *puVar9;
        uVar12 = puVar9[1];
        puVar9 = puVar9 + 2;
        *puVar14 = uVar10;
        puVar14[1] = uVar12;
        puVar14 = puVar14 + 2;
      } while (puVar9 != puVar11);
      uVar7 = 0x20;
    }
    else {
      if (bVar1 == 0xfc) {
        uVar7 = FUN_0e0b2c1c(DAT_0e0b30f8 + 6);
        puVar18[3] = uVar7;
        return;
      }
      if (bVar1 != 0x95) goto switchD_0e0b2f2e_caseD_1;
      FUN_0e0c27fa(DAT_0e0b30f8 + 6,DAT_0e0b30fc,DAT_0e0b30f8[3]);
      uVar7 = 8;
    }
    goto LAB_0e0b2fa0;
  }
  if (-1 < (int)((uint)bVar1 << 0x18)) {
    if (bVar1 < 0xd) {
      switch(bVar1) {
      case 0:
        uVar15 = (uint)(byte)DAT_0e0b30f8[6];
        *DAT_0e0b3108 = DAT_0e0b30f8[6];
        if (uVar15 != 0xb0) goto LAB_0e0b2fc2;
        *(undefined4 *)(DAT_0e0b310c + 0xffc) = DAT_0e0b3110;
        FUN_0e0c1e18(100);
        disableIRQinterrupts();
        do {
          FUN_0e0b2cc8();
          uVar15 = extraout_r3;
LAB_0e0b2fc2:
          puVar9 = DAT_0e0b3118;
          pbVar6 = DAT_0e0b3114;
          if (uVar15 == 0xa0) {
            bVar1 = *DAT_0e0b3114;
            thunk_EXT_FUN_230006e8();
            if ((bVar1 < 2) || (bVar1 == 5)) {
              iVar8 = FUN_0e0bc9f8(0x10);
              *(undefined4 *)(iVar8 + 4) = *(undefined4 *)pbVar6;
              *(undefined4 *)(iVar8 + 8) = *(undefined4 *)(pbVar6 + 4);
              *(byte *)(iVar8 + 0xc) = pbVar6[8];
              FUN_0e0c2154(DAT_0e0b2eac,iVar8);
              FUN_0e0c27ea(iVar8);
              piVar5 = DAT_0e0b2eb0;
              if (*DAT_0e0b2eb0 == 0) {
                FUN_0e0bbbe0(DAT_0e0b2ebc,DAT_0e0b2eb8,0x400,DAT_0e0b2eb4,0,0,0,0xfffffff2,0);
                FUN_0e0c236c(DAT_0e0b2ebc,DAT_0e0b2ec0);
                FUN_0e0bc2ac(DAT_0e0b2ebc);
                *piVar5 = 1;
              }
            }
            return;
          }
          if (uVar15 != 0xc0) {
            return;
          }
          cVar2 = puVar18[7];
          puVar18 = (undefined1 *)0x0;
        } while (cVar2 == '\0');
        if (cVar2 != '\x01') {
          if (cVar2 == '\x02') {
            FUN_0e0bbaf8(DAT_0e0b3ac0 + -0x140,DAT_0e0b3ac0,0x186a,0);
            return;
          }
          if (cVar2 == '\x03') {
            FUN_0e0b3b68();
            return;
          }
          return;
        }
        uVar10 = DAT_0e0b311c[1];
        uVar12 = DAT_0e0b311c[2];
        uVar16 = DAT_0e0b311c[3];
        *DAT_0e0b3118 = *DAT_0e0b311c;
        puVar9[1] = uVar10;
        puVar9[2] = uVar12;
        puVar9[3] = uVar16;
        uVar10 = 8;
        *DAT_0e0b3120 = 1;
        goto LAB_0e0b2ff0;
      default:
        goto switchD_0e0b2f2e_caseD_1;
      case 2:
        uVar7 = DAT_0e0b30f8[3];
        puVar9 = DAT_0e0b3128;
        puVar14 = DAT_0e0b3124;
        goto LAB_0e0b3020;
      case 10:
        *(undefined4 *)(DAT_0e0b3104 + 2) = *(undefined4 *)(DAT_0e0b30f8 + 6);
        if (*(char *)(iVar8 + 0x48) == '\0') {
          *(undefined1 *)(iVar8 + 0x48) = 1;
        }
        break;
      case 0xb:
        if (DAT_0e0b30f8[6] != '\x02') {
          return;
        }
        *(undefined1 *)(DAT_0e0b3104 + 0x48) = DAT_0e0b30f8[7];
        *(ushort *)(iVar8 + 0x4a) = *(ushort *)(puVar18 + 8) << 8 | *(ushort *)(puVar18 + 8) >> 8;
        *(ushort *)(iVar8 + 0x4c) = *(ushort *)(puVar18 + 10) << 8 | *(ushort *)(puVar18 + 10) >> 8;
        break;
      case 0xc:
        (*DAT_0e0c297c)(DAT_0e0b30f8[6]);
        return;
      }
    }
    else {
      if (bVar1 == 0x15) {
        uVar7 = DAT_0e0b30f8[3];
        puVar9 = DAT_0e0b30fc;
        puVar14 = (undefined4 *)(DAT_0e0b30f8 + 6);
      }
      else {
        if (bVar1 != 0x1d) goto switchD_0e0b2f2e_caseD_1;
        uVar7 = DAT_0e0b30f8[3];
        puVar9 = DAT_0e0b312c;
        puVar14 = (undefined4 *)(DAT_0e0b30f8 + 6);
      }
LAB_0e0b3020:
      FUN_0e0c27fa(puVar9,puVar14,uVar7);
    }
    uVar10 = 4;
LAB_0e0b2ff0:
    FUN_0e0b3b10(uVar10,0);
    return;
  }
  switch(bVar1) {
  case 0x80:
    DAT_0e0b30f8[6] = *DAT_0e0b3108;
    goto LAB_0e0b3016;
  case 0x81:
    *(undefined2 *)(DAT_0e0b30f8 + 6) = 0;
    *(undefined4 *)(puVar18 + 8) = DAT_0e0b3100;
    puVar18[0xc] = *(undefined1 *)(DAT_0e0b3104 + 0x48);
    uVar7 = 7;
    break;
  case 0x82:
    puVar11 = DAT_0e0b3128 + 5;
    puVar9 = DAT_0e0b3124;
    puVar14 = DAT_0e0b3128;
    do {
      puVar17 = puVar14 + 1;
      puVar13 = puVar9 + 1;
      *puVar9 = *puVar14;
      puVar9 = puVar13;
      puVar14 = puVar17;
    } while (puVar17 != puVar11);
    *(undefined2 *)puVar13 = *(undefined2 *)puVar17;
    uVar7 = 0x16;
    break;
  default:
switchD_0e0b2f2e_caseD_1:
    *DAT_0e0b30f8 = 0xa3;
    return;
  case 0x8a:
    uVar3 = *(undefined2 *)(DAT_0e0b3104 + 4);
    *(undefined2 *)(DAT_0e0b30f8 + 6) = *(undefined2 *)(DAT_0e0b3104 + 2);
    *(undefined2 *)(puVar18 + 8) = uVar3;
    uVar7 = 4;
    break;
  case 0x8b:
    if (DAT_0e0b30f8[6] != '\x02') goto switchD_0e0b2f2e_caseD_1;
    DAT_0e0b30f8[7] = *(undefined1 *)(DAT_0e0b3104 + 0x48);
    uVar4 = *(ushort *)(iVar8 + 0x4a);
    *(ushort *)(puVar18 + 10) = *(ushort *)(iVar8 + 0x4c) << 8 | *(ushort *)(iVar8 + 0x4c) >> 8;
    *(ushort *)(puVar18 + 8) = uVar4 << 8 | uVar4 >> 8;
    uVar7 = 6;
    break;
  case 0x8c:
    iVar8 = thunk_EXT_FUN_230007dc();
    if (iVar8 == 3) {
      iVar8 = 0;
    }
    puVar18[6] = (char)iVar8;
LAB_0e0b3016:
    uVar7 = 1;
  }
LAB_0e0b2fa0:
  puVar18[3] = uVar7;
  return;
}

