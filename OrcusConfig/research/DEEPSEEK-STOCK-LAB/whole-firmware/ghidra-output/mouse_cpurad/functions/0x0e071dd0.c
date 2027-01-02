
uint FUN_0e071dd0(uint param_1,undefined4 param_2)

{
  byte bVar1;
  undefined1 *puVar2;
  int iVar3;
  undefined2 uVar4;
  uint uVar5;
  int iVar6;
  uint uVar7;
  undefined1 uVar8;
  char cVar9;
  ushort uVar10;
  int iVar11;
  int iVar12;
  int iVar13;
  undefined1 auStackY_98 [128];
  
  iVar3 = DAT_0e071f28;
  puVar2 = DAT_0e071f1c;
  iVar6 = DAT_0e06f39c;
  bVar1 = DAT_0e071f1c[5];
  if (bVar1 < 7) {
    switch(bVar1) {
    case 1:
      uVar5 = *(uint *)(DAT_0e071f1c + 8);
      uVar10 = *(ushort *)(DAT_0e071f1c + 6) << 8 | *(ushort *)(DAT_0e071f1c + 6) >> 8;
      iVar6 = FUN_0e06f050(uVar10);
      if (iVar6 != 0) {
        iVar6 = FUN_0e06f280(uVar10);
        if (iVar6 == 0) goto LAB_0e071e50;
      }
      uVar5 = FUN_0e06f444(uVar10,uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 |
                                  (uVar5 >> 0x10 & 0xff) << 8 | uVar5 >> 0x18);
      break;
    case 2:
      uVar5 = FUN_0e06f280(*(ushort *)(DAT_0e071f1c + 6) << 8 | *(ushort *)(DAT_0e071f1c + 6) >> 8);
      break;
    case 3:
      uVar10 = *(ushort *)(DAT_0e071f1c + 6);
      uVar5 = *(uint *)(DAT_0e071f1c + 8);
      iVar6 = FUN_0e06ffc8();
      if (iVar6 == 1) {
        FUN_0e06d678();
      }
      uVar5 = FUN_0e06f54c(uVar10 << 8 | uVar10 >> 8,
                           (uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 |
                            (uVar5 >> 0x10 & 0xff) << 8 | uVar5 >> 0x18) + 6,DAT_0e071f20,
                           puVar2[0xc]);
      break;
    default:
      goto switchD_0e071de2_caseD_4;
    case 6:
      uVar8 = DAT_0e071f1c[7];
      bVar1 = DAT_0e071f1c[6];
      if (DAT_0e071f28 == 0) {
        uVar5 = 0;
      }
      else {
        iVar12 = 0;
        iVar13 = DAT_0e06f39c + -0x1f;
        iVar11 = DAT_0e06f39c;
        do {
          if (*(ushort *)(iVar12 * 0x44 + iVar13 + 0x19) == (ushort)bVar1) {
            FUN_0e08864a(iVar11,0,0x38);
            FUN_0e0885fc(iVar11,iVar3,uVar8);
            uVar4 = FUN_0e08059e(iVar13,0x15a,0);
            *(undefined2 *)(iVar6 + 0x54b) = uVar4;
            FUN_0e0737f4(0x20,0);
          }
          iVar12 = iVar12 + 1;
          FUN_0e06e6e0();
          iVar11 = iVar11 + 0x44;
        } while (iVar12 != 0x14);
        uVar5 = 1;
      }
      return uVar5;
    }
    if (uVar5 != 0) {
      return uVar5;
    }
    goto LAB_0e071e50;
  }
  if (6 < (bVar1 ^ 0x80)) {
switchD_0e071de2_caseD_4:
    uVar8 = 0xa3;
    goto LAB_0e071e52;
  }
  switch(bVar1) {
  case 0x80:
    uVar5 = FUN_0e06f760(auStackY_98 + 0x84);
    *(undefined2 *)(puVar2 + 6) = 0x300;
    *(undefined2 *)(puVar2 + 8) = 0x20;
    puVar2[0xb] = (char)((uint)param_2 >> 0x10);
    cVar9 = '\x0e';
    puVar2[10] = (char)((uint)param_2 >> 0x18);
    *(ushort *)(puVar2 + 0xc) = (ushort)param_2 << 8 | (ushort)param_2 >> 8;
    break;
  case 0x81:
    uVar10 = *(ushort *)(DAT_0e071f1c + 6) << 8 | *(ushort *)(DAT_0e071f1c + 6) >> 8;
    iVar6 = FUN_0e06f050(uVar10);
    if (iVar6 != 0) {
      uVar5 = FUN_0e0804c6(uVar10);
      uVar5 = uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 | (uVar5 >> 0x10 & 0xff) << 8 |
              uVar5 >> 0x18;
      cVar9 = '\x06';
      *(uint *)(puVar2 + 8) = uVar5;
      break;
    }
    goto LAB_0e071e50;
  default:
    goto switchD_0e071de2_caseD_4;
  case 0x83:
    uVar5 = *(uint *)(DAT_0e071f1c + 8);
    cVar9 = DAT_0e071f1c[0xc];
    uVar5 = FUN_0e06f660(*(ushort *)(DAT_0e071f1c + 6) << 8 | *(ushort *)(DAT_0e071f1c + 6) >> 8,
                         (uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 | (uVar5 >> 0x10 & 0xff) << 8
                         | uVar5 >> 0x18) + 6,DAT_0e071f20,auStackY_98 + 0x84);
    if (uVar5 != 0) {
      puVar2[0xc] = cVar9;
      cVar9 = cVar9 + '\a';
      break;
    }
LAB_0e071e50:
    param_1 = 0;
    uVar8 = 0xa2;
LAB_0e071e52:
    *puVar2 = uVar8;
    return param_1;
  case 0x84:
    uVar5 = FUN_0e06f72c();
    uVar5 = (uVar5 >> 0x10) << 0x18 | (uVar5 >> 0x18) << 0x10 | (uVar5 & 0xff) << 8 |
            uVar5 >> 8 & 0xff;
    cVar9 = '\x02';
    *(short *)(puVar2 + 6) = (short)uVar5;
    break;
  case 0x85:
    uVar5 = FUN_0e06f6c0(DAT_0e071f1c[9],DAT_0e071f24,0x1a);
    uVar7 = (uVar5 + 2) * 2;
    *(ushort *)(puVar2 + 6) = (ushort)((uVar5 & 0xff) << 8) | (ushort)(uVar5 >> 8) & 0xff;
    puVar2[3] = (char)uVar7;
    return uVar7;
  case 0x86:
    uVar5 = FUN_0e06f3a0(DAT_0e071f1c[6],DAT_0e071f2c + 1,DAT_0e071f2c,bVar1 ^ 0x80,param_1);
    cVar9 = puVar2[7] + '\x01';
  }
  puVar2[3] = cVar9;
  return uVar5;
}

