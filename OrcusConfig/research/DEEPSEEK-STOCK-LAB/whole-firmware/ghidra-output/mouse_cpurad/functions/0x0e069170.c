
int FUN_0e069170(uint param_1,int param_2,uint param_3)

{
  char cVar1;
  byte bVar2;
  undefined2 uVar3;
  undefined2 uVar4;
  undefined2 *puVar5;
  char *pcVar6;
  byte *pbVar7;
  int iVar8;
  undefined1 *puVar9;
  uint uVar10;
  uint uVar11;
  undefined8 uVar12;
  
  iVar8 = DAT_0e069204;
  if ((param_2 != 0) && (7 < param_3)) {
    uVar12 = FUN_0e06899c(*(undefined1 *)(DAT_0e069204 + 4));
    puVar9 = (undefined1 *)((ulonglong)uVar12 >> 0x20);
    if (((int)uVar12 != 0) && (*DAT_0e069208 != 0)) {
      uVar10 = *DAT_0e06920c;
      uVar11 = uVar10;
      if (param_1 < uVar10) {
        uVar11 = param_1;
      }
      uVar11 = *DAT_0e069210 + uVar11;
      if (uVar11 < uVar10) {
        *DAT_0e069210 = uVar11;
        return 0;
      }
      *DAT_0e069210 = uVar11 - uVar10 * (uVar11 / uVar10);
      puVar5 = DAT_0e069214;
      *puVar9 = 0x29;
      uVar3 = *puVar5;
      uVar4 = *DAT_0e069218;
      puVar9[2] = (char)uVar3;
      puVar9[3] = (char)((ushort)uVar4 >> 8);
      pcVar6 = DAT_0e06921c;
      puVar9[4] = (char)uVar4;
      cVar1 = *pcVar6;
      puVar9[1] = (char)((ushort)uVar3 >> 8);
      puVar9[5] = cVar1;
      pbVar7 = DAT_0e069220;
      *pcVar6 = cVar1 + '\x01';
      bVar2 = *pbVar7;
      puVar9[6] = bVar2 + 1;
      puVar9[7] = *(undefined1 *)(DAT_0e069224 + (uint)bVar2 * 0x1c);
      return (int)uVar12;
    }
  }
  iVar8 = FUN_0e06899c(*(undefined1 *)(iVar8 + 4));
  if ((iVar8 == 0) && (*DAT_0e069208 != 0)) {
    FUN_0e068a90();
  }
  return 0;
}

