
undefined4 FUN_0e0b1d30(void)

{
  char cVar1;
  int iVar2;
  undefined1 *puVar3;
  undefined4 *puVar4;
  code *pcVar5;
  int iVar6;
  uint uVar7;
  undefined4 extraout_r1;
  undefined4 uVar8;
  
  iVar6 = FUN_0e0b17a8(DAT_0e0b1df8);
  iVar2 = DAT_0e0b1dfc;
  if (iVar6 == 0) {
    uVar7 = FUN_0e0b17cc(DAT_0e0b1e00);
    puVar3 = DAT_0e0b1e08;
    iVar6 = DAT_0e0b1e04;
    cVar1 = *(char *)(iVar2 + 0xe);
    if (cVar1 == '\0') {
      *DAT_0e0b1e08 = *(undefined1 *)(DAT_0e0b1e04 + uVar7 % 0x27);
      puVar3[1] = *(undefined1 *)(iVar6 + (uVar7 + 0x14) % 0x27);
    }
    else if (cVar1 == '\x01') {
      DAT_0e0b1e08[2] = *(undefined1 *)(DAT_0e0b1e04 + (uVar7 + 10) % 0x27);
      puVar3[3] = *(undefined1 *)(iVar6 + (uVar7 + 0x1e) % 0x27);
    }
    uVar8 = *(undefined4 *)(iVar2 + 0x10);
    *DAT_0e0b1e0c = cVar1;
    puVar4 = DAT_0e0b1e14;
    *DAT_0e0b1e10 = uVar8;
    pcVar5 = DAT_0e0b1e18;
    *puVar4 = 0;
    *(undefined2 *)(puVar4 + 1) = 0;
    (*pcVar5)();
    iVar6 = DAT_0e0b1df8;
    *DAT_0e0b1e20 = *(undefined1 *)(DAT_0e0b1e1c + (uint)*(byte *)((int)puVar4 + 2));
    FUN_0e0b1854();
    FUN_0e0b1aec();
    FUN_0e0b1b50();
    FUN_0e0b1a80();
    *(undefined1 *)(iVar6 + 0x189) = 0;
    FUN_0e0b1d00();
    thunk_FUN_0e0bc04c(DAT_0e0b1e24);
    FUN_0e0b17be(iVar6,1);
    if (*(char *)(iVar2 + 1) == '\0') {
      (*DAT_0e0b1e2c)();
    }
    else {
      (*DAT_0e0b1e28)(extraout_r1);
    }
    uVar8 = 1;
  }
  else {
    uVar8 = 4;
  }
  return uVar8;
}

