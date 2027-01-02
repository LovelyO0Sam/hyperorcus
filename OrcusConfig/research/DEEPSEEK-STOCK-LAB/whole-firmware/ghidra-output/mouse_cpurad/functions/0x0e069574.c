
void FUN_0e069574(ushort *param_1,byte *param_2,uint *param_3,int param_4)

{
  int iVar1;
  undefined2 *puVar2;
  uint uVar3;
  int iVar4;
  ushort uVar5;
  ushort uVar6;
  uint uVar7;
  uint uVar8;
  byte bVar9;
  uint uVar10;
  ushort *puVar11;
  ushort *puVar12;
  ushort *puVar13;
  int iVar14;
  bool bVar15;
  
  bVar9 = *param_2;
  uVar10 = (uint)bVar9;
  uVar5 = *param_1;
  uVar7 = *param_3;
  *param_3 = uVar7 - uVar5;
  FUN_0e088616(param_1,param_1 + 1,0x1e,uVar7 - uVar5,param_4);
  iVar1 = DAT_0e069688;
  bVar15 = param_4 != 0;
  uVar5 = *DAT_0e069684;
  param_1[0xf] = uVar5;
  puVar2 = DAT_0e06968c;
  iVar14 = 0xe069595;
  if (bVar15) {
    iVar14 = iVar1;
  }
  uVar7 = (uint)uVar5 + *param_3;
  *param_3 = uVar7;
  uVar7 = uVar7 >> 4;
  *puVar2 = (short)uVar7;
  iVar1 = DAT_0e06969c;
  if (!bVar15) {
    iVar14 = DAT_0e069690;
  }
  iVar4 = 0;
  puVar11 = DAT_0e069694;
  if (!bVar15) {
    puVar11 = DAT_0e069698;
  }
  uVar8 = 100;
  puVar13 = puVar11;
  do {
    if ((uVar7 < *puVar13) || (puVar13[1] <= uVar7)) {
      if (uVar7 < *puVar11) {
        uVar8 = 0;
        break;
      }
      if (puVar11[10] <= uVar7) {
        uVar8 = 100;
        break;
      }
    }
    else {
      uVar3 = 0;
      puVar12 = (ushort *)(iVar14 + iVar4 * 2);
      do {
        if ((*puVar12 <= uVar7) && (uVar7 < puVar12[1])) {
          uVar8 = uVar3 + iVar4 & 0xff;
          break;
        }
        uVar3 = uVar3 + 1 & 0xff;
        puVar12 = puVar12 + 1;
      } while (uVar3 != 10);
    }
    iVar4 = iVar4 + 10;
    puVar13 = puVar13 + 1;
  } while (iVar4 != 0x6e);
  if (uVar8 == uVar10) {
    *(undefined2 *)(DAT_0e06969c + 4) = 0;
    *(undefined2 *)(iVar1 + 6) = 0;
  }
  else {
    if (param_4 == 0) {
      uVar5 = 0;
      if ((uVar8 < uVar10) && (uVar5 = *(short *)(DAT_0e06969c + 6) + 1, 0x1d < uVar5)) {
        bVar9 = bVar9 - 1;
        *(undefined2 *)(DAT_0e06969c + 6) = 0;
      }
      else {
        *(ushort *)(DAT_0e06969c + 6) = uVar5;
      }
      *(undefined2 *)(iVar1 + 4) = 0;
    }
    else {
      if (uVar10 < uVar8) {
        if (uVar7 < *(ushort *)(DAT_0e069688 + 0xb2)) {
          uVar5 = 0x1e;
        }
        else {
          uVar5 = 0xb4;
        }
        uVar6 = *(short *)(DAT_0e06969c + 4) + 1;
        if (uVar6 < uVar5) {
          *(ushort *)(DAT_0e06969c + 4) = uVar6;
        }
        else {
          *(undefined2 *)(DAT_0e06969c + 4) = 0;
          if (uVar10 < 99) {
            bVar9 = bVar9 + 1;
          }
        }
      }
      else {
        *(undefined2 *)(DAT_0e06969c + 4) = 0;
      }
      *(undefined2 *)(iVar1 + 6) = 0;
    }
    *param_2 = bVar9;
  }
  return;
}

