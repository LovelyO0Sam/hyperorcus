
void FUN_0e06e420(undefined1 *param_1)

{
  undefined4 *puVar1;
  undefined1 uVar2;
  int iVar3;
  int iVar4;
  undefined1 *puVar5;
  
  iVar3 = DAT_0e06e4a8;
  if (param_1 == (undefined1 *)0x0) {
    return;
  }
  uVar2 = *param_1;
  if (*DAT_0e06e4a4 == '\0') {
    iVar4 = FUN_0e06fff0();
    iVar3 = DAT_0e06e4a8;
    if (iVar4 != 1) goto LAB_0e06e462;
    *(undefined1 *)((uint)*(byte *)(DAT_0e06e4a8 + 4) * 0xe9 + DAT_0e06e4a8 + 0x55) = uVar2;
    iVar4 = 0;
    puVar5 = DAT_0e06e4ac;
    do {
      uVar2 = FUN_0e06ffd0(*(undefined1 *)(iVar3 + 0x55));
      iVar4 = iVar4 + 1;
      *puVar5 = uVar2;
      iVar3 = iVar3 + 0xe9;
      puVar5 = puVar5 + 1;
    } while (iVar4 != 3);
  }
  else {
    iVar4 = 0;
    *(undefined1 *)((uint)*(byte *)(DAT_0e06e4a8 + 4) * 0xe9 + DAT_0e06e4a8 + 0x55) = uVar2;
    puVar5 = DAT_0e06e4ac;
    do {
      uVar2 = FUN_0e06ffd0(*(undefined1 *)(iVar3 + 0x55));
      iVar4 = iVar4 + 1;
      *puVar5 = uVar2;
      iVar3 = iVar3 + 0xe9;
      puVar5 = puVar5 + 1;
    } while (iVar4 != 3);
  }
  FUN_0e07381c(8,0);
  FUN_0e06ffb8(5);
LAB_0e06e462:
  puVar1 = DAT_0e06e4b0;
  *(undefined1 *)((int)DAT_0e06e4b0 + 9) = 1;
  *puVar1 = 0;
  *(undefined2 *)(puVar1 + 1) = 0;
  *(undefined1 *)((int)puVar1 + 7) = 1;
  return;
}

