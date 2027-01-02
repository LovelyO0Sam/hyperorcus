
undefined4 FUN_0e07b078(void)

{
  byte bVar1;
  char *pcVar2;
  undefined4 uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  byte bVar7;
  char *pcVar8;
  
  pcVar2 = DAT_0e07b10c;
  if (*DAT_0e07b10c == '\0') {
    iVar6 = 0x10;
    uVar4 = 0xe080;
    uVar5 = 0;
    do {
      iVar6 = iVar6 + -1;
      uVar5 = uVar5 + (uVar4 & 1) & 0xff;
      uVar4 = uVar4 >> 1;
    } while (iVar6 != 0);
    if (uVar5 == 4) {
      uVar5 = 0;
      pcVar8 = DAT_0e07b10c;
      do {
        bVar7 = 0;
        uVar4 = 0xe080;
        while( true ) {
          bVar1 = (byte)(uVar4 >> 8);
          iVar6 = LZCOUNT((uVar4 >> 7 & 1) << 0x18 |
                          (uint)(byte)(((bVar1 >> 5 & 1) << 1 | bVar1 >> 6 & 1) << 1 | bVar1 >> 7)
                          << 0x10);
          if ((uVar5 & 0xff) <= (uint)bVar7) break;
          uVar4 = uVar4 & ~(1 << iVar6);
          bVar7 = bVar7 + 1;
        }
        uVar4 = uVar5 + 1;
        pcVar8[0x14] = (char)iVar6;
        pcVar2[iVar6 + 0x48] = (char)uVar5;
        iVar6 = DAT_0e07b110;
        pcVar8 = pcVar8 + 0xc;
        uVar5 = uVar4;
      } while (uVar4 != 4);
      uVar5 = 0;
      do {
        if ((1 << (uVar5 >> 2 & 0xff) & 0xe080U) != 0) {
          *(undefined4 *)(uVar5 + iVar6) = 0;
        }
        uVar5 = uVar5 + 4;
      } while (uVar5 != 0x40);
      FUN_0e0757e4(0x6d);
      uVar3 = DAT_0e07b114;
      *pcVar2 = '\x01';
    }
    else {
      uVar3 = DAT_0e07b11c;
    }
  }
  else {
    uVar3 = DAT_0e07b118;
  }
  return uVar3;
}

