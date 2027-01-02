
void FUN_230034e0(void)

{
  int iVar1;
  uint uVar2;
  
  iVar1 = DAT_23003704;
  if (*(int *)(DAT_23003700 + 0x21c) == 1) {
    *(undefined4 *)(DAT_23003700 + 0x21c) = 0;
    uVar2 = *(byte *)(iVar1 + 0x186) - 1;
    if (uVar2 < 6) {
                    /* WARNING: Could not recover jumptable at 0x23003500. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (*(code *)(&switchD_23003500::switchdataD_23003504 +
                (&switchD_23003500::switchdataD_23003504)[uVar2]))();
      return;
    }
  }
  iVar1 = DAT_23003700;
  if (*(int *)(DAT_23003700 + 0x208) == 1) {
    *(undefined4 *)(DAT_23003700 + 0x208) = 0;
    *(undefined4 *)(DAT_23003708 + 0x508) = 0x10;
  }
  if (*(int *)(iVar1 + 0x20c) == 1) {
    if (((*(char *)(DAT_23003704 + 0x186) == '\x06') && (*DAT_2300370c == '\x01')) &&
       (*(int *)(DAT_23003710 + 0x300) << 0xb < 0)) {
      *(uint *)(iVar1 + 0x400) = *(uint *)(iVar1 + 0x400) & 0xfffffffb;
      iVar1 = DAT_23003708;
      *(undefined4 *)(DAT_23003708 + 0x508) = 8;
      *(undefined4 *)(iVar1 + 0x504) = 1;
      *(undefined4 *)(iVar1 + 0x504) = 4;
    }
    *(undefined4 *)(DAT_23003700 + 0x20c) = 0;
  }
  return;
}

