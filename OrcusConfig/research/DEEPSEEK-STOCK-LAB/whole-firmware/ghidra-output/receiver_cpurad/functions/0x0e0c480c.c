
void FUN_0e0c480c(void)

{
  int iVar1;
  byte *pbVar2;
  undefined1 *puVar3;
  ushort *puVar4;
  int iVar5;
  undefined4 *puVar6;
  int iVar7;
  uint uVar8;
  code *pcVar9;
  
  iVar1 = DAT_0e0c4924;
  iVar7 = FUN_0e0c2328(DAT_0e0c4924);
  if ((iVar7 != 0) && (*(char *)(iVar1 + 6) != '\0')) {
    *(undefined2 *)(iVar1 + 6) = 0x100;
    pbVar2 = DAT_0e0c492c;
    *DAT_0e0c4928 = 0;
    iVar7 = DAT_0e0c4934;
    *DAT_0e0c4930 = 0;
    puVar3 = DAT_0e0c4938;
    *pbVar2 = 0;
    *puVar3 = 0;
    puVar4 = DAT_0e0c4940;
    *DAT_0e0c493c = 0;
    *(int *)(iVar7 + 0xed0) = iVar1 + 0x89;
    *puVar4 = 1000;
    FUN_0e0c4434();
    iVar5 = DAT_0e0c4948;
    puVar3 = DAT_0e0c4944;
    if (*(char *)(iVar1 + 8) == '\0') {
      *(undefined4 *)(iVar7 + 0xe30) = *(undefined4 *)(DAT_0e0c4948 + 0x10);
      *puVar3 = 1;
      *(undefined4 *)(iVar7 + 0xe3c) = 1;
      *(undefined4 *)(iVar7 + 0xe40) = 2;
      *(undefined4 *)(iVar7 + 0x710) = 0x1c;
      *(uint *)(iVar7 + 0x708) =
           (uint)*(byte *)(DAT_0e0c495c + (uint)*DAT_0e0c4958 * 2 + (uint)*pbVar2);
      uVar8 = (uint)*puVar4;
    }
    else {
      *DAT_0e0c4944 = 0;
      *(undefined4 *)(iVar7 + 0xe3c) = 0;
      *(undefined4 *)(iVar7 + 0xe40) = 1;
      *(undefined4 *)(iVar7 + 0x710) = 3;
      uVar8 = 2000;
      *(uint *)(iVar7 + 0x708) = (uint)*(byte *)(DAT_0e0c494c + (uint)*pbVar2);
    }
    puVar6 = DAT_0e0c4950;
    DAT_0e0c4950[0x153] = uVar8;
    puVar6[0x152] = puVar6[0x153] + -0x14;
    iVar7 = DAT_0e0c4954;
    *(undefined4 *)(DAT_0e0c4954 + 0x504) = 2;
    *(undefined4 *)(iVar7 + 0x504) = 1;
    *(undefined4 *)(iVar7 + 0x504) = 4;
    thunk_FUN_0e0b570c(0x2c);
    puVar6 = DAT_0e0c4950;
    iVar7 = DAT_0e0c4934;
    *(uint *)(DAT_0e0c4934 + 0x400) = *(uint *)(DAT_0e0c4934 + 0x400) & 0xfffffffe;
    *(undefined4 *)(iVar7 + 4) = 1;
    *(undefined1 *)(iVar1 + 0x189) = 1;
    thunk_FUN_0e0b570c(0x28);
    puVar6[3] = 1;
    *puVar6 = 1;
    if (*(char *)(iVar1 + 8) == '\0') {
      pcVar9 = *(code **)(iVar5 + 0x14);
    }
    else {
      pcVar9 = *(code **)(iVar5 + 0x24);
    }
    if (pcVar9 != (code *)0x0) {
      (*pcVar9)();
    }
    puVar6[0x10] = 1;
    puVar6[0x150] = 0;
  }
  return;
}

