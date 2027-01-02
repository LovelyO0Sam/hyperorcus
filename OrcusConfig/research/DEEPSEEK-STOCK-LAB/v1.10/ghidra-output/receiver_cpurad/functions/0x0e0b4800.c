
undefined4 FUN_0e0b4800(void)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 uVar3;
  
  FUN_0e0c2814(DAT_0e0b4898,0,0x44);
  puVar1 = DAT_0e0b489c;
  *DAT_0e0b489c = 0;
  puVar1[1] = 0;
  puVar1[2] = 0;
  puVar1 = DAT_0e0b48a0;
  *DAT_0e0b48a0 = 0;
  puVar1[1] = 0;
  puVar1[2] = 0;
  FUN_0e0b47b0();
  iVar2 = DAT_0e0b48a8;
  if (*(char *)(DAT_0e0b48a4 + 0x48) == '\0') {
    uVar3 = DAT_0e0b48d4;
  }
  else {
    uVar3 = *(undefined4 *)(DAT_0e0b48a4 + 2);
  }
  *(undefined4 *)(DAT_0e0b48a8 + 0x10) = uVar3;
  *(undefined2 *)(iVar2 + 6) = 1000;
  *(undefined1 *)(iVar2 + 0xe) = 1;
  *(undefined1 *)(iVar2 + 1) = 1;
  *(undefined2 *)(iVar2 + 2) = 0x101;
  *(undefined2 *)(iVar2 + 10) = 0x37b0;
  *(undefined2 *)(iVar2 + 0xc) = 0x42;
  *(undefined4 *)(iVar2 + 0x18) = 0;
  *(undefined4 *)(iVar2 + 0x14) = DAT_0e0b48ac;
  *(undefined4 *)(iVar2 + 0x1c) = DAT_0e0b48b0;
  *(undefined4 *)(iVar2 + 0x20) = DAT_0e0b48b4;
  *(undefined4 *)(iVar2 + 0x28) = DAT_0e0b48b8;
  *(undefined4 *)(iVar2 + 0x24) = DAT_0e0b48bc;
  *(undefined4 *)(iVar2 + 0x2c) = DAT_0e0b48c0;
  *(undefined4 *)(iVar2 + 0x30) = DAT_0e0b48c4;
  *(undefined4 *)(iVar2 + 0x34) = DAT_0e0b48c8;
  *(undefined4 *)(iVar2 + 0x38) = DAT_0e0b48cc;
  *(undefined4 *)(iVar2 + 0x3c) = DAT_0e0b48d0;
  iVar2 = thunk_EXT_FUN_23000824();
  if (iVar2 == 1) {
    FUN_0e0b46b8();
    uVar3 = 1;
  }
  else {
    uVar3 = 2;
  }
  return uVar3;
}

