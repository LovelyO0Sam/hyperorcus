
void FUN_0e06f1f0(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  char *pcVar3;
  char *pcVar4;
  undefined4 *puVar5;
  int iVar6;
  undefined4 local_34;
  undefined2 local_30 [10];
  undefined4 auStack_1c [2];
  
  iVar6 = 0;
  pcVar4 = DAT_0e06f240;
  do {
    if (*pcVar4 == '\x01') {
      FUN_0e08864a(&local_34,0,0x1a);
      local_30[0] = 0xffff;
      puVar5 = &local_34;
      pcVar3 = pcVar4;
      do {
        uVar1 = *puVar5;
        uVar2 = puVar5[1];
        puVar5 = puVar5 + 2;
        *(undefined4 *)pcVar3 = uVar1;
        *(undefined4 *)(pcVar3 + 4) = uVar2;
        pcVar3 = pcVar3 + 8;
      } while (puVar5 != auStack_1c);
      *(undefined2 *)pcVar3 = *(undefined2 *)puVar5;
    }
    iVar6 = iVar6 + 1;
    FUN_0e06e6e0();
    pcVar4 = pcVar4 + 0x1a;
  } while (iVar6 != 0x1e);
  return;
}

