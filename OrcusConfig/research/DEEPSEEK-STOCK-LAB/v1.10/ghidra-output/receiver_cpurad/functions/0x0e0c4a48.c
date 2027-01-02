
void FUN_0e0c4a48(int param_1)

{
  char cVar1;
  int iVar2;
  undefined4 uVar3;
  int iVar4;
  undefined1 *puVar5;
  uint uVar6;
  code *UNRECOVERED_JUMPTABLE;
  
  if (param_1 == 1) {
    FUN_0e0c463c();
    *DAT_0e0c4aec = 0;
    iVar2 = DAT_0e0c4af0;
    *(undefined1 *)(DAT_0e0c4af0 + 4) = 0;
    *(undefined1 *)(iVar2 + 8) = 1;
    *DAT_0e0c4af4 = 10;
    UNRECOVERED_JUMPTABLE = *(code **)(DAT_0e0c4af8 + 0x24);
  }
  else {
    if (param_1 != 0) {
      return;
    }
    FUN_0e0c463c();
    uVar3 = DAT_0e0c4afc;
    *(undefined1 *)(DAT_0e0c4af0 + 8) = 0;
    *DAT_0e0c4aec = 0;
    iVar2 = DAT_0e0c4af8;
    uVar6 = FUN_0e0c234c(uVar3);
    puVar5 = DAT_0e0c4b04;
    iVar4 = DAT_0e0c4b00;
    cVar1 = *(char *)(iVar2 + 0xe);
    if (cVar1 == '\0') {
      *DAT_0e0c4b04 = *(undefined1 *)(DAT_0e0c4b00 + uVar6 % 0x27);
      puVar5[1] = *(undefined1 *)(iVar4 + (uVar6 + 0x14) % 0x27);
    }
    else if (cVar1 == '\x01') {
      DAT_0e0c4b04[2] = *(undefined1 *)(DAT_0e0c4b00 + (uVar6 + 10) % 0x27);
      puVar5[3] = *(undefined1 *)(iVar4 + (uVar6 + 0x1e) % 0x27);
    }
    FUN_0e0c4434();
    *DAT_0e0c4af4 = 0xb;
    UNRECOVERED_JUMPTABLE = *(code **)(iVar2 + 0x2c);
  }
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e0c4a72. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)();
  return;
}

