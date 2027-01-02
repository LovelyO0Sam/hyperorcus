
int FUN_0e083316(int param_1)

{
  short sVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  uint *puVar5;
  int iVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  uint uVar10;
  
  iVar8 = *(int *)(param_1 + 0x10);
  puVar5 = *(uint **)(param_1 + 4);
  iVar6 = *(int *)(iVar8 + 0xac);
  FUN_0e08571c(iVar8 + 0x84);
  FUN_0e085e9e(iVar6 + 0x90);
  FUN_0e08308c(iVar6 + 0xa8);
  FUN_0e08308c(iVar6 + 0xac);
  FUN_0e085e9e(iVar6 + 0x9c);
  FUN_0e085eae(iVar6 + 0x9c,0xffffffff);
  *(undefined4 *)(iVar6 + 0x33c) = 0;
  *(undefined4 *)(iVar6 + 0x334) = 0;
  uVar10 = 0;
  uVar7 = 0;
  *(byte *)(iVar8 + 0x80) = *(byte *)(iVar8 + 0x80) & 0x95 | 0x6a;
  *(byte *)(*(int *)(param_1 + 0x10) + 0x80) =
       *(byte *)(*(int *)(param_1 + 0x10) + 0x80) & 0xee | 0x11;
  uVar4 = puVar5[0xc];
  sVar1 = (*(byte *)(iVar8 + 0x80) & 1) + 0x3ff;
  uVar9 = ((puVar5[0xb] & 0x3fff) >> 10) + 1;
  do {
    if (((3 << (uVar7 << 1 & 0xff) & puVar5[10]) >> (uVar7 << 1 & 0xff) & 0xfffffffd) == 0) {
      iVar2 = uVar10 * 0x20;
      iVar6 = puVar5[3] + uVar10 * 0x20;
      if (uVar7 == 0) {
        *(byte *)(iVar6 + 0x12) = *(byte *)(iVar6 + 0x12) | 1;
        *(undefined2 *)(puVar5[3] + iVar2 + 0x10) = 0x40;
      }
      else {
        *(byte *)(iVar6 + 0x12) = *(byte *)(iVar6 + 0x12) | 4;
        *(byte *)(puVar5[3] + iVar2 + 0x12) = *(byte *)(puVar5[3] + iVar2 + 0x12) | 2;
        *(byte *)(puVar5[3] + iVar2 + 0x12) = *(byte *)(puVar5[3] + iVar2 + 0x12) | 8;
        *(byte *)(puVar5[3] + iVar2 + 0x12) =
             *(byte *)(puVar5[3] + iVar2 + 0x12) & 0xef | (*(byte *)(iVar8 + 0x80) & 1) << 4;
        *(short *)(puVar5[3] + iVar2 + 0x10) = sVar1;
      }
      *(byte *)(puVar5[3] + iVar2 + 0x12) = *(byte *)(puVar5[3] + iVar2 + 0x12) | 0x40;
      *(char *)(puVar5[3] + iVar2 + 0x18) = (char)uVar7;
      iVar6 = FUN_0e0828de(param_1,iVar2 + puVar5[3]);
      if (iVar6 != 0) {
        return iVar6;
      }
      uVar10 = uVar10 + 1;
      if (puVar5[1] <= uVar10) break;
    }
    uVar7 = uVar7 + 1;
  } while (uVar7 < uVar9);
  uVar7 = 0;
  uVar10 = 0;
  uVar4 = ((uVar4 & 0x3fffffff) >> 0x1a) + 1;
  do {
    if ((3 << (uVar7 << 1 & 0xff) & puVar5[10]) >> (uVar7 << 1 & 0xff) < 2) {
      iVar2 = uVar10 * 0x20;
      iVar6 = puVar5[2] + uVar10 * 0x20;
      if (uVar7 == 0) {
        *(byte *)(iVar6 + 0x12) = *(byte *)(iVar6 + 0x12) | 1;
        *(undefined2 *)(puVar5[2] + iVar2 + 0x10) = 0x40;
      }
      else {
        *(byte *)(iVar6 + 0x12) = *(byte *)(iVar6 + 0x12) | 4;
        *(byte *)(puVar5[2] + iVar2 + 0x12) = *(byte *)(puVar5[2] + iVar2 + 0x12) | 2;
        *(byte *)(puVar5[2] + iVar2 + 0x12) = *(byte *)(puVar5[2] + iVar2 + 0x12) | 8;
        *(byte *)(puVar5[2] + iVar2 + 0x12) =
             *(byte *)(puVar5[2] + iVar2 + 0x12) & 0xef | (*(byte *)(iVar8 + 0x80) & 1) << 4;
        *(short *)(puVar5[2] + iVar2 + 0x10) = sVar1;
      }
      *(byte *)(puVar5[2] + iVar2 + 0x12) = *(byte *)(puVar5[2] + iVar2 + 0x12) | 0x20;
      *(byte *)(puVar5[2] + iVar2 + 0x18) = (byte)uVar7 | 0x80;
      iVar6 = FUN_0e0828de(param_1,iVar2 + puVar5[2]);
      if (iVar6 != 0) {
        return iVar6;
      }
      uVar10 = uVar10 + 1;
      uVar3 = *puVar5;
      if (uVar4 <= *puVar5) {
        uVar3 = uVar4;
      }
      if (uVar3 <= uVar10) break;
    }
    uVar7 = uVar7 + 1;
  } while (uVar7 < uVar9);
  (*(code *)puVar5[7])(param_1);
  return 0;
}

