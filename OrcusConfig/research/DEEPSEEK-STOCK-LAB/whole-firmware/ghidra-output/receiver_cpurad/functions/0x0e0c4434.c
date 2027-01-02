
void FUN_0e0c4434(void)

{
  byte bVar1;
  char cVar2;
  bool bVar3;
  uint *puVar4;
  int iVar5;
  int iVar6;
  byte *pbVar7;
  uint uVar8;
  uint uVar9;
  uint uVar10;
  int iVar11;
  byte *pbVar12;
  uint uVar13;
  uint uVar14;
  uint uVar15;
  byte bVar16;
  
  pbVar7 = DAT_0e0c4564;
  iVar6 = DAT_0e0c4560;
  iVar5 = DAT_0e0c455c;
  puVar4 = DAT_0e0c4554;
  iVar11 = 0;
  bVar3 = false;
  uVar8 = *DAT_0e0c4554;
  cVar2 = *(char *)(DAT_0e0c4558 + 0xe);
  do {
    uVar10 = *(byte *)(iVar5 + iVar11 * 0x15) - 1;
    pbVar12 = (byte *)(iVar11 + DAT_0e0c4568);
    uVar9 = uVar8;
LAB_0e0c4466:
    do {
      uVar13 = uVar9;
      if (uVar9 == 0) {
        uVar13 = 1;
      }
      if (uVar10 == 0) {
        uVar14 = 0;
        uVar8 = uVar9;
      }
      else {
        uVar15 = 0xffffffff;
        for (uVar8 = 0x80000000; (uVar10 & uVar8) == 0; uVar8 = uVar8 >> 1) {
          uVar15 = uVar15 >> 1;
        }
        do {
          uVar8 = (uVar13 - iVar6 * ((int)uVar13 / iVar6)) * 0x41a7 +
                  ((int)uVar13 / DAT_0e0c4570) * 0xb14;
          if ((int)uVar9 < 1) {
            uVar8 = uVar8 + 0x7fffffff;
          }
          uVar14 = uVar8 & uVar15;
          uVar13 = uVar8;
        } while (uVar10 < uVar14);
        bVar3 = true;
      }
      bVar1 = *(byte *)(uVar14 + iVar11 * 0x15 + iVar5 + 1);
      *pbVar12 = bVar1;
      uVar9 = uVar8;
      if (cVar2 == '\0') {
        bVar16 = *pbVar7;
        if (bVar16 < bVar1) {
          bVar16 = bVar1 - bVar16;
        }
        else {
          bVar16 = bVar16 - bVar1;
        }
        if (bVar16 < 3) goto LAB_0e0c4466;
        bVar16 = pbVar7[1];
        if (bVar16 < bVar1) {
          bVar16 = bVar1 - bVar16;
        }
        else {
          bVar16 = bVar16 - bVar1;
        }
      }
      else {
        if (cVar2 != '\x01') break;
        bVar16 = pbVar7[2];
        if (bVar16 < bVar1) {
          bVar16 = bVar1 - bVar16;
        }
        else {
          bVar16 = bVar16 - bVar1;
        }
        if (bVar16 < 3) goto LAB_0e0c4466;
        bVar16 = pbVar7[3];
        if (bVar16 < bVar1) {
          bVar16 = bVar1 - bVar16;
        }
        else {
          bVar16 = bVar16 - bVar1;
        }
      }
    } while (bVar16 < 3);
    iVar11 = iVar11 + 1;
    if (iVar11 == 5) {
      *DAT_0e0c456c = uVar13;
      if (bVar3) {
        *puVar4 = uVar8;
      }
      return;
    }
  } while( true );
}

