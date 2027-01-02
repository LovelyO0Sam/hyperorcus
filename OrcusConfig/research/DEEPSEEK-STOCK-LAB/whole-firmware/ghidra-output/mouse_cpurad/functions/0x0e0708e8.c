
void FUN_0e0708e8(void)

{
  byte bVar1;
  byte bVar2;
  undefined2 uVar3;
  undefined4 *puVar4;
  int iVar5;
  undefined2 *puVar6;
  undefined1 uVar7;
  undefined4 *puVar8;
  undefined4 *puVar9;
  code *pcVar10;
  int iVar11;
  int iVar12;
  undefined4 *puVar14;
  undefined4 *puVar13;
  undefined1 *puVar15;
  
  FUN_0e06f1f0();
  FUN_0e0804e8();
  iVar5 = DAT_0e0709e8;
  puVar4 = DAT_0e0709e4;
  bVar1 = *(byte *)(DAT_0e0709e8 + 4);
  iVar11 = (uint)bVar1 * 0xe9 + DAT_0e0709e8;
  puVar8 = DAT_0e0709e4;
  puVar13 = (undefined4 *)(iVar11 + 0x3f);
  do {
    puVar14 = puVar13 + 1;
    puVar9 = puVar8 + 1;
    *puVar8 = *puVar13;
    puVar8 = puVar9;
    puVar13 = puVar14;
  } while (puVar14 != (undefined4 *)(iVar11 + 0x5f));
  *(undefined1 *)puVar9 = *(undefined1 *)puVar14;
  puVar6 = DAT_0e0709ec;
  bVar2 = *(byte *)((int)puVar4 + 1);
  iVar12 = (uint)bVar1 * 0xe9 + iVar5;
  uVar3 = *(undefined2 *)((int)puVar4 + (uint)bVar2 * 4 + 2);
  *(undefined2 *)(iVar12 + 0x37) = uVar3;
  *puVar6 = uVar3;
  iVar11 = DAT_0e0709f0;
  uVar3 = *(undefined2 *)(puVar4 + bVar2 + 1);
  *(undefined2 *)(iVar12 + 0x39) = uVar3;
  puVar6[1] = uVar3;
  FUN_0e068c18();
  pcVar10 = *(code **)(*(int *)(iVar11 + 4) + 0x17);
  if (pcVar10 != (code *)0x0) {
    (*pcVar10)(*(undefined1 *)((uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5 + 0x56));
  }
  pcVar10 = *(code **)(*(int *)(iVar11 + 4) + 0x1b);
  if (pcVar10 != (code *)0x0) {
    (*pcVar10)(*(undefined1 *)((uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5 + 0x5b));
  }
  pcVar10 = *(code **)(*(int *)(iVar11 + 4) + 0x23);
  if (pcVar10 != (code *)0x0) {
    (*pcVar10)(*(undefined1 *)((uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5 + 0x58));
  }
  pcVar10 = *(code **)(*(int *)(iVar11 + 4) + 0x27);
  if (pcVar10 != (code *)0x0) {
    (*pcVar10)(*(undefined1 *)((uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5 + 0x5c));
  }
  pcVar10 = *(code **)(*(int *)(iVar11 + 4) + 0x1f);
  if (pcVar10 != (code *)0x0) {
    (*pcVar10)(*(undefined1 *)((uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5 + 0x57));
  }
  iVar12 = 0;
  iVar11 = DAT_0e0709e8;
  puVar15 = DAT_0e0709f4;
  do {
    uVar7 = FUN_0e06ffa8(*(undefined1 *)(iVar11 + 0x55));
    iVar12 = iVar12 + 1;
    *puVar15 = uVar7;
    iVar11 = iVar11 + 0xe9;
    puVar15 = puVar15 + 1;
  } while (iVar12 != 3);
  FUN_0e06ff90(3);
  FUN_0e0885fc(DAT_0e0709f8,(uint)*(byte *)(iVar5 + 4) * 0xe9 + iVar5 + 0x6f,0x80);
  FUN_0e07022c(2);
  return;
}

