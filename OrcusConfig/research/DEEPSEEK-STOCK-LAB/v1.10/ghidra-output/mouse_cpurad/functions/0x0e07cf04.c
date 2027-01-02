
void FUN_0e07cf04(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  undefined1 *puVar4;
  int iVar5;
  undefined4 in_r3;
  
  iVar3 = FUN_0e0886b6(DAT_0e07cf58,0,0xa8,DAT_0e07cf58,in_r3);
  uVar1 = DAT_0e07cf5c;
  *(undefined4 *)(iVar3 + 0x10) = 3;
  *(undefined4 *)(iVar3 + 0x14) = 3;
  uVar2 = DAT_0e07cf60;
  *(undefined4 *)(iVar3 + 0x18) = uVar1;
  *(undefined4 *)(iVar3 + 0x1c) = uVar2;
  *(undefined4 *)(iVar3 + 0x20) = 0x400;
  iVar5 = 0;
  *(undefined4 *)(iVar3 + 0x28) = 0;
  *(undefined4 *)(iVar3 + 0x24) = 0;
  *(undefined4 *)(iVar3 + 0x2c) = 0;
  *(undefined4 *)(iVar3 + 0x60) = uVar1;
  *(undefined4 *)(iVar3 + 100) = DAT_0e07cf64;
  *(undefined4 *)(iVar3 + 0x68) = 0x10;
  *(undefined4 *)(iVar3 + 0x70) = 0;
  *(undefined4 *)(iVar3 + 0x6c) = 0;
  *(undefined4 *)(iVar3 + 0x74) = 0;
  DataMemoryBarrier(0x1f);
  puVar4 = DAT_0e07cf68;
  do {
    puVar4 = puVar4 + -1;
    *(undefined1 *)(iVar3 + iVar5) = *puVar4;
    iVar5 = iVar5 + 1;
  } while (iVar5 != 0x10);
  DataMemoryBarrier(0x1f);
  return;
}

