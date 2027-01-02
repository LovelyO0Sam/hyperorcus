
void FUN_0e08bc14(int param_1)

{
  ushort uVar1;
  byte *pbVar2;
  byte bVar3;
  uint uVar4;
  
  pbVar2 = DAT_0e08bc8c;
  if ((uint)(param_1 + *(int *)(DAT_0e08bc8c + 8)) < 50000) {
    *(int *)(DAT_0e08bc8c + 8) = param_1 + *(int *)(DAT_0e08bc8c + 8);
    return;
  }
  uVar1 = *(ushort *)(DAT_0e08bc8c + 2);
  pbVar2[8] = 0;
  pbVar2[9] = 0;
  pbVar2[10] = 0;
  pbVar2[0xb] = 0;
  if (uVar1 == 0) {
    return;
  }
  uVar4 = ((uint)*(ushort *)(pbVar2 + 4) * 100) / (uint)uVar1 & 0xff;
  if (uVar4 < 0x1f) {
    if (4 < uVar4) {
      pbVar2[0xc] = 0;
      pbVar2[0xd] = 0;
      goto LAB_0e08bc50;
    }
    pbVar2[0xc] = 0;
    if ((byte)(pbVar2[0xd] + 1) < 3) {
      pbVar2[0xd] = pbVar2[0xd] + 1;
      goto LAB_0e08bc50;
    }
    pbVar2[0xd] = 0;
    if (*pbVar2 == 0) goto LAB_0e08bc50;
    bVar3 = *pbVar2 - 1;
  }
  else {
    pbVar2[0xd] = 0;
    if ((byte)(pbVar2[0xc] + 1) < 3) {
      pbVar2[0xc] = pbVar2[0xc] + 1;
      goto LAB_0e08bc50;
    }
    pbVar2[0xc] = 0;
    if (2 < *pbVar2) goto LAB_0e08bc50;
    bVar3 = *pbVar2 + 1;
  }
  *pbVar2 = bVar3;
LAB_0e08bc50:
  pbVar2[2] = 0;
  pbVar2[3] = 0;
  pbVar2[4] = 0;
  pbVar2[5] = 0;
  return;
}

