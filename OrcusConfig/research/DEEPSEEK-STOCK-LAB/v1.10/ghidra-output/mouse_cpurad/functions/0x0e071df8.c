
uint FUN_0e071df8(uint param_1,undefined4 param_2)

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
  
  iVar3 = DAT_0e071f50;
  puVar2 = DAT_0e071f44;
  iVar6 = DAT_0e06f3c4;
  bVar1 = DAT_0e071f44[5];
  if (bVar1 < 7) {
    switch(bVar1) {
    case 1:
      uVar5 = *(uint *)(DAT_0e071f44 + 8);
      uVar10 = *(ushort *)(DAT_0e071f44 + 6) << 8 | *(ushort *)(DAT_0e071f44 + 6) >> 8;
      iVar6 = FUN_0e06f078(uVar10);
      if (iVar6 != 0) {
        iVar6 = FUN_0e06f2a8(uVar10);
        if (iVar6 == 0) goto LAB_0e071e78;
      }
      uVar5 = FUN_0e06f46c(uVar10,uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 |
                                  (uVar5 >> 0x10 & 0xff) << 8 | uVar5 >> 0x18);
      break;
    case 2:
      uVar5 = FUN_0e06f2a8(*(ushort *)(DAT_0e071f44 + 6) << 8 | *(ushort *)(DAT_0e071f44 + 6) >> 8);
      break;
    case 3:
      uVar10 = *(ushort *)(DAT_0e071f44 + 6);
      uVar5 = *(uint *)(DAT_0e071f44 + 8);
      iVar6 = FUN_0e06fff0();
      if (iVar6 == 1) {
        FUN_0e06d69c();
      }
      uVar5 = FUN_0e06f574(uVar10 << 8 | uVar10 >> 8,
                           (uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 |
                            (uVar5 >> 0x10 & 0xff) << 8 | uVar5 >> 0x18) + 6,DAT_0e071f48,
                           puVar2[0xc]);
      break;
    default:
      goto switchD_0e071e0a_caseD_4;
    case 6:
      uVar8 = DAT_0e071f44[7];
      bVar1 = DAT_0e071f44[6];
      if (DAT_0e071f50 == 0) {
        uVar5 = 0;
      }
      else {
        iVar12 = 0;
        iVar13 = DAT_0e06f3c4 + -0x1f;
        iVar11 = DAT_0e06f3c4;
        do {
          if (*(ushort *)(iVar12 * 0x44 + iVar13 + 0x19) == (ushort)bVar1) {
            FUN_0e0886b6(iVar11,0,0x38);
            FUN_0e088668(iVar11,iVar3,uVar8);
            uVar4 = FUN_0e08060a(iVar13,0x15a,0);
            *(undefined2 *)(iVar6 + 0x54b) = uVar4;
            FUN_0e07381c(0x20,0);
          }
          iVar12 = iVar12 + 1;
          FUN_0e06e704();
          iVar11 = iVar11 + 0x44;
        } while (iVar12 != 0x14);
        uVar5 = 1;
      }
      return uVar5;
    }
    if (uVar5 != 0) {
      return uVar5;
    }
    goto LAB_0e071e78;
  }
  if (6 < (bVar1 ^ 0x80)) {
switchD_0e071e0a_caseD_4:
    uVar8 = 0xa3;
    goto LAB_0e071e7a;
  }
  switch(bVar1) {
  case 0x80:
    uVar5 = FUN_0e06f788(auStackY_98 + 0x84);
    *(undefined2 *)(puVar2 + 6) = 0x300;
    *(undefined2 *)(puVar2 + 8) = 0x20;
    puVar2[0xb] = (char)((uint)param_2 >> 0x10);
    cVar9 = '\x0e';
    puVar2[10] = (char)((uint)param_2 >> 0x18);
    *(ushort *)(puVar2 + 0xc) = (ushort)param_2 << 8 | (ushort)param_2 >> 8;
    break;
  case 0x81:
    uVar10 = *(ushort *)(DAT_0e071f44 + 6) << 8 | *(ushort *)(DAT_0e071f44 + 6) >> 8;
    iVar6 = FUN_0e06f078(uVar10);
    if (iVar6 != 0) {
      uVar5 = FUN_0e080532(uVar10);
      uVar5 = uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 | (uVar5 >> 0x10 & 0xff) << 8 |
              uVar5 >> 0x18;
      cVar9 = '\x06';
      *(uint *)(puVar2 + 8) = uVar5;
      break;
    }
    goto LAB_0e071e78;
  default:
    goto switchD_0e071e0a_caseD_4;
  case 0x83:
    uVar5 = *(uint *)(DAT_0e071f44 + 8);
    cVar9 = DAT_0e071f44[0xc];
    uVar5 = FUN_0e06f688(*(ushort *)(DAT_0e071f44 + 6) << 8 | *(ushort *)(DAT_0e071f44 + 6) >> 8,
                         (uVar5 << 0x18 | (uVar5 >> 8 & 0xff) << 0x10 | (uVar5 >> 0x10 & 0xff) << 8
                         | uVar5 >> 0x18) + 6,DAT_0e071f48,auStackY_98 + 0x84);
    if (uVar5 != 0) {
      puVar2[0xc] = cVar9;
      cVar9 = cVar9 + '\a';
      break;
    }
LAB_0e071e78:
    param_1 = 0;
    uVar8 = 0xa2;
LAB_0e071e7a:
    *puVar2 = uVar8;
    return param_1;
  case 0x84:
    uVar5 = FUN_0e06f754();
    uVar5 = (uVar5 >> 0x10) << 0x18 | (uVar5 >> 0x18) << 0x10 | (uVar5 & 0xff) << 8 |
            uVar5 >> 8 & 0xff;
    cVar9 = '\x02';
    *(short *)(puVar2 + 6) = (short)uVar5;
    break;
  case 0x85:
    uVar5 = FUN_0e06f6e8(DAT_0e071f44[9],DAT_0e071f4c,0x1a);
    uVar7 = (uVar5 + 2) * 2;
    *(ushort *)(puVar2 + 6) = (ushort)((uVar5 & 0xff) << 8) | (ushort)(uVar5 >> 8) & 0xff;
    puVar2[3] = (char)uVar7;
    return uVar7;
  case 0x86:
    uVar5 = FUN_0e06f3c8(DAT_0e071f44[6],DAT_0e071f54 + 1,DAT_0e071f54,bVar1 ^ 0x80,param_1);
    cVar9 = puVar2[7] + '\x01';
  }
  puVar2[3] = cVar9;
  return uVar5;
}

