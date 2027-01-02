
void FUN_0e067840(void)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  undefined4 in_r3;
  
  thunk_FUN_0e075800(0x2c);
  iVar1 = DAT_0e067a0c;
  *(undefined4 *)(DAT_0e067a0c + 0x10) = 1;
  *(undefined4 *)(iVar1 + 0x710) = 0x18;
  *(undefined4 *)(iVar1 + 0x500) = 9;
  uVar3 = DAT_0e067a10;
  *(undefined4 *)(iVar1 + 0x704) = 1;
  *(undefined4 *)(iVar1 + 0xe34) = uVar3;
  *(undefined4 *)(iVar1 + 0xe38) = DAT_0e067a14;
  *(undefined4 *)(iVar1 + 0xe2c) = DAT_0e067a18;
  *(undefined4 *)(iVar1 + 0xe30) = *(undefined4 *)(DAT_0e067a1c + 0x18);
  *DAT_0e067a20 = 2;
  *(undefined4 *)(iVar1 + 0xe3c) = 2;
  *(undefined4 *)(iVar1 + 0xe40) = 4;
  *(undefined4 *)(iVar1 + 0xed0) = 0;
  *(uint *)(iVar1 + 0xe20) = (-0x611 >> (*(uint *)(iVar1 + 0x500) & 0xf) & 1U ^ 1) << 0x18 | 6;
  *(undefined4 *)(iVar1 + 0xe28) = DAT_0e067a24;
  *(undefined4 *)(iVar1 + 0xe4c) = 0xffff;
  uVar3 = DAT_0e067a28;
  *(undefined4 *)(iVar1 + 0xe44) = 2;
  *(undefined4 *)(iVar1 + 0xe48) = uVar3;
  *(undefined4 *)(iVar1 + 0x200) = 0;
  *(undefined4 *)(iVar1 + 0x208) = 0;
  *(undefined4 *)(iVar1 + 0x204) = 0;
  *(undefined4 *)(iVar1 + 0x21c) = 0;
  *(undefined4 *)(iVar1 + 0x220) = 0;
  *(undefined4 *)(iVar1 + 0x488) = 0x8c;
  thunk_FUN_0e075828(0x2c,1,1,0x8c,in_r3);
  thunk_FUN_0e075800(0x2c);
  *(undefined4 *)(DAT_0e067a2c + 0x184) = 0x1000;
  *(uint *)(iVar1 + 0x7e4) = *(uint *)(iVar1 + 0x7e4) & 0xff000fff | 0x12c000;
  iVar2 = DAT_0e067a30;
  if (*(int *)(DAT_0e067a30 + 0x458) != -1) {
    *(undefined4 *)(iVar1 + 0x734) = *(undefined4 *)(DAT_0e067a30 + 0x458);
  }
  if (*(int *)(iVar2 + 0x45c) != -1) {
    *(undefined4 *)(iVar1 + 0x738) = *(undefined4 *)(iVar2 + 0x45c);
  }
  if (*(int *)(iVar2 + 0x460) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x73c) = *(undefined4 *)(iVar2 + 0x460);
  }
  iVar1 = DAT_0e067a30;
  if (*(int *)(DAT_0e067a30 + 0x464) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x740) = *(undefined4 *)(DAT_0e067a30 + 0x464);
  }
  if (*(int *)(iVar1 + 0x468) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x74c) = *(undefined4 *)(iVar1 + 0x468);
  }
  if (*(int *)(iVar1 + 0x46c) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x7d8) = *(undefined4 *)(iVar1 + 0x46c);
  }
  iVar1 = DAT_0e067a30;
  if (*(int *)(DAT_0e067a30 + 0x470) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x840) = *(undefined4 *)(DAT_0e067a30 + 0x470);
  }
  if (*(int *)(iVar1 + 0x474) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x844) = *(undefined4 *)(iVar1 + 0x474);
  }
  iVar2 = DAT_0e067a0c;
  if (*(int *)(iVar1 + 0x478) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x848) = *(undefined4 *)(iVar1 + 0x478);
  }
  if (*(int *)(DAT_0e067a30 + 0x47c) != -1) {
    *(undefined4 *)(DAT_0e067a0c + 0x84c) = *(undefined4 *)(DAT_0e067a30 + 0x47c);
  }
  iVar1 = DAT_0e067a0c;
  if ((*(int *)(iVar2 + 0x8a0) == -0x80000000) || (*(int *)(iVar2 + 0x8a0) == DAT_0e067a34)) {
    *(undefined4 *)(DAT_0e067a0c + 0x8a0) = DAT_0e067a38;
  }
  *(undefined4 *)(iVar1 + 0x8a4) = DAT_0e067a3c;
  *(undefined4 *)(iVar1 + 0x7ac) = DAT_0e067a40;
  *(undefined4 *)(iVar1 + 0x7b0) = DAT_0e067a44;
  *(undefined4 *)(iVar1 + 0x7b4) = DAT_0e067a48;
  return;
}

