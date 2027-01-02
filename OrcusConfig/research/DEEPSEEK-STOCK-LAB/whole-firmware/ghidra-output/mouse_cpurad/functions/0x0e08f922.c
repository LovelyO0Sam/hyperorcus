
/* WARNING: Control flow encountered bad instruction data */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0e08f922(uint param_1,int param_2,int param_3)

{
  undefined1 uVar1;
  undefined1 uVar2;
  undefined1 uVar3;
  undefined1 uVar4;
  undefined1 uVar5;
  int iVar6;
  undefined4 uVar7;
  uint uVar8;
  uint uVar9;
  
  uRam0000001d = *(undefined1 *)(*(byte *)(bRam00000007 + 7) + 7);
  *(char *)(param_2 + 0x1a) = (char)param_2;
  param_1 = param_1 >> 0x18;
  uRam000000e8 = (undefined1)((uint)param_2 >> 0x18);
  uRam000000e9 = 0xb7;
  *(undefined1 *)(param_1 + 4) = 0xb7;
  *(undefined1 *)(param_1 + 4) = 0xb7;
  uRam000000bc = 0;
  *(undefined1 *)(param_2 + 5) = 0;
  *(undefined1 *)(param_2 + 5) = 0;
  *(undefined1 *)(param_3 + 6) = 0xb7;
  *(undefined1 *)(param_3 + 6) = 0xb7;
  DAT_000000bd = 0xb7;
  bRam00000007 = 0;
  *(undefined1 *)(param_1 + 7) = 0xb7;
  *(undefined1 *)(param_1 + 7) = 0xb7;
  uVar9 = uRam0e08fdb8;
  NMI = 0xb7;
  uVar8 = uRam0e08fdb8 >> 0x18;
  *(undefined1 *)(param_2 + 8) = uVar1;
  *(undefined1 *)(param_2 + 8) = uVar1;
  *(undefined1 *)(uVar8 + 9) = uVar1;
  uVar1 = (undefined1)(uVar9 >> 0x18);
  *(undefined1 *)(uVar8 + 9) = uVar1;
  uRam000000c0 = 0xb7;
  *(undefined1 *)(param_2 + 9) = 0xb7;
  *(undefined1 *)(param_2 + 9) = 0xb7;
  iVar6 = iRam0e08fe54;
  uRam0000000a = (undefined1)((uint)FUN_0e08fe1c >> 0x18);
  uRam000000ef = uRam0000000a;
  *(undefined1 *)(iRam0e08fe54 + 0xb) = 0xb7;
  *(undefined1 *)(iVar6 + 0xb) = 0xb7;
  uVar9 = uRam0e08fe88;
  uRam0000000b = 0xb7;
  uVar8 = uRam0e08fe88 >> 0x18;
  *(undefined1 *)(uVar8 + 0xc) = uVar2;
  *(undefined1 *)(uVar8 + 0xc) = uVar2;
  *(undefined1 *)(param_3 + 0xc) = uVar2;
  uVar2 = (undefined1)(uVar9 >> 0x18);
  *(undefined1 *)(param_3 + 0xc) = uVar2;
  uVar9 = uRam0e09000c >> 0x18;
  *(undefined1 *)(param_2 + 0xc) = 0xb7;
  *(undefined1 *)(param_2 + 0xc) = 0xb7;
  *(undefined1 *)(uVar9 + 0xd) = 0xb7;
  *(undefined1 *)(uVar9 + 0xd) = 0xb7;
  uVar7 = _FUN_0e090040;
  uRam000000f2 = uVar3;
  *(undefined1 *)(param_1 + 0xd) = uVar3;
  uVar3 = (undefined1)((uint)uVar7 >> 0x18);
  *(undefined1 *)(param_1 + 0xd) = uVar3;
  uVar7 = DAT_0e0900a8;
  DAT_0000000e = 0xb7;
  uRam000000f3 = 0xb7;
  *(undefined1 *)(param_3 + 0xf) = uVar4;
  *(undefined1 *)(param_3 + 0xf) = uVar4;
  uVar4 = (undefined1)((uint)uVar7 >> 0x18);
  uVar9 = DAT_0e0900dc >> 0x18;
  uRam000000c6 = uVar4;
  *(undefined1 *)(uVar9 + 0x10) = 0xb7;
  *(undefined1 *)(uVar9 + 0x10) = 0xb7;
  *(undefined1 *)(param_3 + 0x10) = 0xb7;
  *(undefined1 *)(param_3 + 0x10) = 0xb7;
  uVar9 = DAT_0e090110;
  uVar8 = DAT_0e090110 >> 0x18;
  *(undefined1 *)(param_1 + 0x10) = uVar5;
  *(undefined1 *)(param_1 + 0x10) = uVar5;
  *(undefined1 *)(uVar8 + 0x11) = uVar5;
  uVar5 = (undefined1)(uVar9 >> 0x18);
  *(undefined1 *)(uVar8 + 0x11) = uVar5;
  uRam000000f6 = 0xb7;
  *(undefined1 *)(param_1 + 0x11) = 0xb7;
  *(undefined1 *)(param_1 + 0x11) = 0xb7;
  uRam000000c9 = 0;
  *(undefined1 *)(param_2 + 0x12) = 0;
  *(undefined1 *)(param_2 + 0x12) = 0;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

