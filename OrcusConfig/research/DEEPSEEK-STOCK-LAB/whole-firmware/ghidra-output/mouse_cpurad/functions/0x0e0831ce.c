
undefined4 FUN_0e0831ce(int param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  uint *puVar1;
  int iVar2;
  byte bVar3;
  int iVar4;
  
  iVar4 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  puVar1 = (uint *)FUN_0e0830aa(*(undefined4 *)(param_1 + 4),*(undefined1 *)(param_2 + 0x18),param_3
                                ,*(int *)(param_1 + 0x10),param_4);
  *puVar1 = *puVar1 & 0xffdfffff | 0x10000000;
  *(byte *)(param_2 + 0x14) = *(byte *)(param_2 + 0x14) & 0xfd;
  iVar2 = thunk_FUN_0e0857fa(param_2);
  if (iVar2 != 0) {
    if (*(char *)(param_2 + 0x18) < '\0') {
      bVar3 = *(byte *)(param_2 + 0x18) & 0x7f;
    }
    else {
      bVar3 = *(byte *)(param_2 + 0x18) + 0x10;
    }
    FUN_0e0831b0(iVar4 + 0xa8,bVar3);
    thunk_FUN_0e085e3c(iVar4 + 0x90,2);
  }
  return 0;
}

