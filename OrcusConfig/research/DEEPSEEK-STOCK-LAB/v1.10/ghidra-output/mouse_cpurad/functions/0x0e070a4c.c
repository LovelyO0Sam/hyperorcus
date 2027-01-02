
void FUN_0e070a4c(void)

{
  ushort uVar1;
  bool bVar2;
  undefined2 uVar3;
  uint uVar4;
  undefined4 uVar5;
  undefined4 uVar6;
  undefined4 *puVar7;
  undefined4 *puVar8;
  int iVar9;
  int iVar10;
  undefined4 *puVar11;
  int iVar12;
  
  iVar10 = 1;
  bVar2 = false;
  (*(code *)**(undefined4 **)(DAT_0e070ad8 + 8))(DAT_0e070ad8,DAT_0e070ae0,DAT_0e070adc,0x110);
  iVar9 = DAT_0e070adc;
  puVar11 = DAT_0e070ae4;
  do {
    iVar12 = iVar9 + 0x10;
    uVar1 = *(ushort *)(iVar9 + 0x50);
    uVar4 = FUN_0e08060a(iVar12,0x10,0);
    if (uVar1 != uVar4) {
      FUN_0e0886b6(iVar12,0,0x50);
      puVar7 = (undefined4 *)(iVar9 + 0x18);
      puVar8 = puVar11;
      do {
        uVar5 = *puVar8;
        uVar6 = puVar8[1];
        puVar8 = puVar8 + 2;
        *puVar7 = uVar5;
        puVar7[1] = uVar6;
        puVar7 = puVar7 + 2;
      } while (puVar8 != puVar11 + 4);
      *(undefined2 *)puVar7 = *(undefined2 *)puVar8;
      *(undefined1 *)(iVar9 + 0x11) = 0x12;
      *(char *)(iVar9 + 0x10) = (char)iVar10;
      uVar3 = FUN_0e08060a(iVar12,0x10,0);
      bVar2 = true;
      *(undefined2 *)(iVar9 + 0x50) = uVar3;
    }
    iVar10 = iVar10 + 1;
    iVar9 = iVar9 + 0x50;
    puVar11 = (undefined4 *)((int)puVar11 + 0x12);
  } while (iVar10 != 4);
  if (bVar2) {
    FUN_0e070a24();
    return;
  }
  return;
}

