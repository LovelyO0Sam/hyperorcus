
undefined4 FUN_0e06f134(uint param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  char *pcVar3;
  undefined4 *puVar4;
  int iVar5;
  char *pcVar6;
  undefined4 local_34;
  undefined2 local_30 [10];
  undefined4 auStack_1c [2];
  
  pcVar3 = DAT_0e06f1a0;
  iVar5 = 0;
  pcVar6 = DAT_0e06f1a0;
  while ((*pcVar6 != '\x01' || ((byte)pcVar6[1] != param_1))) {
    iVar5 = iVar5 + 1;
    FUN_0e06e6e0();
    pcVar6 = pcVar6 + 0x1a;
    if (iVar5 == 0x1e) {
      return 0;
    }
  }
  FUN_0e08864a(&local_34,0,0x1a);
  pcVar3 = pcVar3 + iVar5 * 0x1a;
  local_30[0] = 0xffff;
  puVar4 = &local_34;
  do {
    uVar1 = *puVar4;
    uVar2 = puVar4[1];
    puVar4 = puVar4 + 2;
    *(undefined4 *)pcVar3 = uVar1;
    *(undefined4 *)(pcVar3 + 4) = uVar2;
    pcVar3 = pcVar3 + 8;
  } while (puVar4 != auStack_1c);
  *(undefined2 *)pcVar3 = *(undefined2 *)puVar4;
  if (*DAT_0e06f1a4 != 0) {
    *DAT_0e06f1a4 = *DAT_0e06f1a4 + -1;
  }
  return 1;
}

