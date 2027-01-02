
undefined4 FUN_0e06f15c(uint param_1)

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
  
  pcVar3 = DAT_0e06f1c8;
  iVar5 = 0;
  pcVar6 = DAT_0e06f1c8;
  while ((*pcVar6 != '\x01' || ((byte)pcVar6[1] != param_1))) {
    iVar5 = iVar5 + 1;
    FUN_0e06e704();
    pcVar6 = pcVar6 + 0x1a;
    if (iVar5 == 0x1e) {
      return 0;
    }
  }
  FUN_0e0886b6(&local_34,0,0x1a);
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
  if (*DAT_0e06f1cc != 0) {
    *DAT_0e06f1cc = *DAT_0e06f1cc + -1;
  }
  return 1;
}

