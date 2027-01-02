
void FUN_0e06e3fc(undefined1 *param_1)

{
  undefined4 *puVar1;
  undefined1 uVar2;
  int iVar3;
  int iVar4;
  undefined1 *puVar5;
  
  iVar3 = DAT_0e06e484;
  if (param_1 == (undefined1 *)0x0) {
    return;
  }
  uVar2 = *param_1;
  if (*DAT_0e06e480 == '\0') {
    iVar4 = FUN_0e06ffc8();
    iVar3 = DAT_0e06e484;
    if (iVar4 != 1) goto LAB_0e06e43e;
    *(undefined1 *)((uint)*(byte *)(DAT_0e06e484 + 4) * 0xe9 + DAT_0e06e484 + 0x55) = uVar2;
    iVar4 = 0;
    puVar5 = DAT_0e06e488;
    do {
      uVar2 = FUN_0e06ffa8(*(undefined1 *)(iVar3 + 0x55));
      iVar4 = iVar4 + 1;
      *puVar5 = uVar2;
      iVar3 = iVar3 + 0xe9;
      puVar5 = puVar5 + 1;
    } while (iVar4 != 3);
  }
  else {
    iVar4 = 0;
    *(undefined1 *)((uint)*(byte *)(DAT_0e06e484 + 4) * 0xe9 + DAT_0e06e484 + 0x55) = uVar2;
    puVar5 = DAT_0e06e488;
    do {
      uVar2 = FUN_0e06ffa8(*(undefined1 *)(iVar3 + 0x55));
      iVar4 = iVar4 + 1;
      *puVar5 = uVar2;
      iVar3 = iVar3 + 0xe9;
      puVar5 = puVar5 + 1;
    } while (iVar4 != 3);
  }
  FUN_0e0737f4(8,0);
  FUN_0e06ff90(5);
LAB_0e06e43e:
  puVar1 = DAT_0e06e48c;
  *(undefined1 *)((int)DAT_0e06e48c + 9) = 1;
  *puVar1 = 0;
  *(undefined2 *)(puVar1 + 1) = 0;
  *(undefined1 *)((int)puVar1 + 7) = 1;
  return;
}

