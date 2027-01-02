
bool FUN_0e06e53c(undefined2 *param_1)

{
  undefined2 uVar1;
  undefined4 *puVar2;
  int iVar3;
  
  if (param_1 != (undefined2 *)0x0) {
    uVar1 = *param_1;
    iVar3 = (uint)*(byte *)(DAT_0e06e57c + 4) * 0xe9 + DAT_0e06e57c;
    *(undefined2 *)(iVar3 + 0x3b) = uVar1;
    *(undefined2 *)(iVar3 + 0x3d) = uVar1;
    *(undefined1 *)(iVar3 + 0x5e) = 1;
    FUN_0e068c18();
    FUN_0e07381c(8,0xff);
    FUN_0e070254(0x21);
    puVar2 = DAT_0e06e580;
    *(undefined1 *)((int)DAT_0e06e580 + 9) = 1;
    *puVar2 = 0;
    *(undefined2 *)(puVar2 + 1) = 0;
    *(undefined1 *)((int)puVar2 + 7) = 1;
  }
  return param_1 != (undefined2 *)0x0;
}

