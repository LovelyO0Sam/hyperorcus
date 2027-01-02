
void FUN_0e074eb0(uint param_1)

{
  uint *puVar1;
  uint uVar2;
  
  puVar1 = DAT_0e074eec;
  uVar2 = *DAT_0e074eec;
  if (param_1 < 6) {
    *DAT_0e074eec = uVar2 & 0xfffffffc;
LAB_0e074ed2:
    uVar2 = *puVar1 & 0xfffffffb;
  }
  else {
    if (param_1 < 0x22) {
      *DAT_0e074eec = uVar2 & 0xfffffffd | 1;
      if (param_1 < 8) goto LAB_0e074ed2;
    }
    else {
      *DAT_0e074eec = uVar2 | 3;
    }
    uVar2 = *puVar1 | 4;
  }
  *puVar1 = uVar2;
  return;
}

