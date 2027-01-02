
undefined4 FUN_0e03c434(int param_1)

{
  char *pcVar1;
  int *piVar2;
  int iVar3;
  
  pcVar1 = DAT_0e03c4a4;
  iVar3 = *(int *)(param_1 + 4);
  piVar2 = *(int **)(param_1 + 0x10);
  if (*DAT_0e03c4a4 == '\0') {
    FUN_0e042c2e(DAT_0e03c4a8);
    FUN_0e03fe30(DAT_0e03c4a8,DAT_0e03c4ac,0x200,0xffffffff,0);
    *pcVar1 = '\x01';
  }
  *piVar2 = iVar3;
  *(bool *)(piVar2 + 0x32) = *(uint *)(iVar3 + 0x14) < *(uint *)(iVar3 + 0x20);
  FUN_0e042b08(piVar2 + 0x11);
  FUN_0e042bb8(piVar2 + 0x16,DAT_0e03c4b0);
  FUN_0e042b16(piVar2 + 0x1a,0,1);
  piVar2[0x2f] = -1;
  piVar2[0x30] = -1;
  piVar2[0x2e] = -1;
  return 0;
}

