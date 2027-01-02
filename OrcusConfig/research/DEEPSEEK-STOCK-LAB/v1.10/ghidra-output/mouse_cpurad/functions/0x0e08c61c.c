
void FUN_0e08c61c(void)

{
  char *pcVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined1 *puVar4;
  byte *pbVar5;
  undefined4 extraout_r1;
  undefined4 *extraout_r1_00;
  int iVar6;
  
  puVar2 = DAT_0e08c7e8;
  pcVar1 = DAT_0e08c7e4;
  if ((*DAT_0e08c7e4 != '\0') && (DAT_0e08c7e4[3] != '\0')) {
    DAT_0e08c7e8[0x88] = 0;
    puVar2[4] = 1;
    iVar3 = DAT_0e08c7f0;
    do {
      if (puVar2[0x88] != 0) break;
    } while (puVar2[0x148] != 0);
    *DAT_0e08c7ec = 0;
    puVar4 = DAT_0e08c7f4;
    pcVar1[3] = '\0';
    *puVar4 = 0;
    puVar4 = DAT_0e08c7f8;
    pcVar1[4] = '\x01';
    *puVar4 = 0;
    pbVar5 = DAT_0e08c800;
    *DAT_0e08c7fc = 0;
    puVar2 = DAT_0e08c7e8;
    *DAT_0e08c804 = 0;
    puVar4 = DAT_0e08c808;
    *pbVar5 = 0;
    *puVar4 = 0;
    *DAT_0e08c80c = 0;
    *DAT_0e08c810 = 0;
    *DAT_0e08c814 = 0;
    *DAT_0e08c818 = 0;
    *DAT_0e08c81c = 0;
    *DAT_0e08c820 = 0;
    puVar2[0x3b4] = iVar3;
    FUN_0e08c4d8();
    FUN_0e08be3c(pcVar1[5],iVar3 + -0x80);
    thunk_FUN_0e088668(iVar3,extraout_r1,(byte)pcVar1[6] + 1);
    iVar3 = DAT_0e08c828;
    if (pcVar1[5] == '\0') {
      *DAT_0e08c824 = 1;
      puVar2[0x38c] = *(undefined4 *)(iVar3 + 0x18);
      puVar2[0x38f] = 1;
      puVar2[0x390] = 2;
      puVar2[0x1c4] = 0x1c;
      puVar2[0x1c2] = (uint)*(byte *)(DAT_0e08c83c + (uint)*DAT_0e08c838 * 2 + (uint)*pbVar5);
      iVar6 = DAT_0e08c830;
      *(uint *)(DAT_0e08c830 + 0x54c) = (uint)*DAT_0e08c840;
      *(int *)(iVar6 + 0x540) = *(int *)(iVar6 + 0x54c) + -100;
      *(int *)(iVar6 + 0x548) = *(int *)(iVar6 + 0x54c) + -0x11;
      *(undefined4 *)(iVar6 + 0x544) = 0;
      *(undefined4 *)(iVar6 + 0x550) = 0;
    }
    else {
      *DAT_0e08c824 = 0;
      iVar6 = DAT_0e08c82c;
      puVar2[0x38c] = *(undefined4 *)(iVar3 + 0x1c);
      puVar2[0x38f] = 0;
      puVar2[0x390] = 1;
      puVar2[0x1c4] = 3;
      puVar2[0x1c2] = (uint)*(byte *)(iVar6 + (uint)*pbVar5);
      iVar6 = DAT_0e08c830;
      *(undefined4 *)(DAT_0e08c830 + 0x54c) = 500;
      *(int *)(iVar6 + 0x540) = *(int *)(iVar6 + 0x54c) + -100;
      *(int *)(iVar6 + 0x548) = *(int *)(iVar6 + 0x54c) + -0x11;
      *(undefined4 *)(iVar6 + 0x544) = 0;
      *(undefined4 *)(iVar6 + 0x550) = 0;
    }
    *(int *)(iVar6 + 0x554) = *(int *)(iVar6 + 0x54c) + -0x2f;
    puVar2 = DAT_0e08c7e8;
    *(int *)(iVar6 + 0x558) = *(int *)(iVar6 + 0x54c) + -10;
    iVar6 = DAT_0e08c834;
    *(undefined4 *)(DAT_0e08c834 + 0x504) = 2;
    *(undefined4 *)(iVar6 + 0x508) = 1;
    *(undefined4 *)(iVar6 + 0x504) = 8;
    *(undefined4 *)(iVar6 + 0x504) = 0x10;
    puVar2[0x100] = puVar2[0x100] | 4;
    puVar2[0x100] = puVar2[0x100] | 0x40000;
    FUN_0e08bcdc();
    iVar6 = DAT_0e08c830;
    *puVar2 = 1;
    pcVar1[0x186] = '\x01';
    *(undefined4 *)(iVar6 + 0x308) = 0x100000;
    *(undefined4 *)(iVar6 + 0x304) = 0x200000;
    *(undefined4 *)(iVar6 + 0xc) = 1;
    FUN_0e08bbe8();
    *extraout_r1_00 = 1;
    FUN_0e08bd1c();
    if ((pcVar1[5] != '\0') && (*(code **)(iVar3 + 0x30) != (code *)0x0)) {
                    /* WARNING: Could not recover jumptable at 0x0e08c786. Too many branches */
                    /* WARNING: Treating indirect jump as call */
      (**(code **)(iVar3 + 0x30))();
      return;
    }
  }
  return;
}

