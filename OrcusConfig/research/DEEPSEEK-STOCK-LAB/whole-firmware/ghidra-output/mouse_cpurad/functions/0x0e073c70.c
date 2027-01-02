
void FUN_0e073c70(undefined4 param_1,uint param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined2 uVar3;
  byte bStack_14;
  byte bStack_13;
  byte bStack_11;
  byte bStack_10;
  byte local_e;
  byte bStack_d;
  int local_c;
  
  iVar1 = DAT_0e073d90;
  *(undefined4 *)(DAT_0e073d90 + 0x704) = 1;
  *(undefined4 *)(iVar1 + 0xe44) = 0;
  *(undefined4 *)(iVar1 + 0xe48) = 0;
  *(undefined4 *)(iVar1 + 0xe3c) = 0;
  *(undefined4 *)(iVar1 + 0xe40) = 1;
  if (param_2 == 2) {
    *(undefined4 *)(iVar1 + 0xe34) = 0xcc;
    uVar2 = 0xcccccccc;
  }
  else {
    if (param_2 < 3) {
      if (param_2 == 0) {
        *(undefined4 *)(iVar1 + 0xe34) = 0xab;
        uVar2 = 0xabababab;
        goto LAB_0e073c9e;
      }
      uVar2 = 0x6a;
    }
    else {
      if (param_2 != 0xff) {
        return;
      }
      uVar2 = 0xdc;
    }
    *(undefined4 *)(iVar1 + 0xe34) = uVar2;
    uVar2 = DAT_0e073d94;
  }
LAB_0e073c9e:
  *(undefined4 *)(iVar1 + 0xe2c) = uVar2;
  iVar1 = DAT_0e073d90;
  bStack_13 = 0;
  bStack_11 = 0;
  bStack_14 = 0;
  bStack_10 = 0xff;
  local_e = 4;
  bStack_d = 1;
  local_c = 1;
  switch(param_1) {
  case 4:
  case 9:
  case 10:
    bStack_13 = 1;
    uVar3 = 0x107;
    break;
  case 5:
  case 6:
    bStack_14 = 2;
    bStack_13 = 3;
    bStack_11 = 3;
    local_e = 3;
    bStack_d = 0;
    *(undefined4 *)(DAT_0e073d90 + 0xe44) = 0x103;
    *(undefined4 *)(iVar1 + 0xe48) = 0;
    uVar3 = 0x116;
    break;
  default:
    uVar3 = 0x106;
    break;
  case 0xf:
    bStack_13 = 2;
    bStack_10 = 0x7f;
    local_e = 0;
    bStack_d = 0;
    local_c = 0;
    uVar3 = 0x85;
  }
  *DAT_0e073d98 = uVar3;
  iVar1 = DAT_0e073d90;
  *(uint *)(DAT_0e073d90 + 0xe20) =
       (uint)bStack_11 << 0x1d | (uint)bStack_14 << 0x16 | (uint)bStack_13 << 0x18 | 8;
  *(uint *)(iVar1 + 0xe28) =
       (uint)local_e << 0x10 | (uint)bStack_d << 0x18 | (uint)bStack_10 | local_c << 0x19;
  return;
}

