
void FUN_0e06c75c(undefined4 param_1)

{
  undefined1 uVar1;
  undefined1 *puVar2;
  int iVar3;
  
  *DAT_0e06c798 = 5;
  *DAT_0e06c79c = param_1;
  *DAT_0e06c7a0 = 0;
  puVar2 = DAT_0e06c7a4;
  *DAT_0e06c7a4 = 5;
  iVar3 = (uint)*(byte *)(DAT_0e06c7a8 + 4) * 0xe9 + DAT_0e06c7a8;
  *(undefined2 *)(puVar2 + 2) = *(undefined2 *)(iVar3 + 0x1f);
  puVar2[5] = *(undefined1 *)(iVar3 + 0xd);
  puVar2[6] = *(undefined1 *)(iVar3 + 0x22);
  uVar1 = *(undefined1 *)(iVar3 + 0x24);
  puVar2[7] = *(undefined1 *)(iVar3 + 0x23);
  puVar2[8] = uVar1;
  return;
}

