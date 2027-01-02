
void FUN_0e067f18(undefined1 *param_1)

{
  undefined2 uVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined1 uVar4;
  
  *param_1 = *DAT_0e067f70;
  param_1[1] = *DAT_0e067f74;
  param_1[2] = *DAT_0e067f78;
  uVar1 = *DAT_0e067f7c;
  param_1[4] = (char)uVar1;
  iVar2 = DAT_0e067f80;
  param_1[3] = (char)((ushort)uVar1 >> 8);
  param_1[5] = *(undefined1 *)(iVar2 + 1);
  param_1[6] = *(undefined1 *)(iVar2 + 0x186);
  uVar4 = *(undefined1 *)(iVar2 + 4);
  param_1[7] = *(undefined1 *)(iVar2 + 3);
  param_1[8] = uVar4;
  uVar4 = FUN_0e06c524(2);
  param_1[9] = uVar4;
  uVar4 = FUN_0e06c524(0);
  puVar3 = DAT_0e067f84;
  param_1[10] = uVar4;
  param_1[0xb] = (char)*puVar3;
  param_1[0xc] = *DAT_0e067f88;
  param_1[0xd] = *DAT_0e067f8c;
  return;
}

