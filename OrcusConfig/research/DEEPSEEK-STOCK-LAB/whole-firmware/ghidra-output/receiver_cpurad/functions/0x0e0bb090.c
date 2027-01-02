
void FUN_0e0bb090(void)

{
  int *piVar1;
  undefined4 uVar2;
  int *piVar3;
  
  *DAT_0e0bb13c = 1;
  FUN_0e0bb060(3);
  FUN_0e0bca28();
  FUN_0e0bb060(4);
  piVar1 = DAT_0e0bb144;
  piVar3 = DAT_0e0bb140;
  while (piVar3 < piVar1) {
    FUN_0e0bbb60(*piVar3,piVar3[1],piVar3[2],piVar3[3],piVar3[4],piVar3[5],piVar3[6],piVar3[7],
                 piVar3[8],piVar3[9]);
    *(int **)(*piVar3 + 0x54) = piVar3;
    piVar3 = piVar3 + 0xc;
  }
  FUN_0e0bc0b0();
  uVar2 = DAT_0e0bb148;
  for (piVar3 = DAT_0e0bb140; piVar3 < piVar1; piVar3 = piVar3 + 0xc) {
    if (piVar3[0xb] != -1 || piVar3[10] != -1) {
      if (piVar3[10] == 0 && piVar3[0xb] == 0) {
        FUN_0e0bc2ac();
      }
      else {
        FUN_0e0bc600(*piVar3 + 0x18,uVar2);
      }
    }
  }
  FUN_0e0bc0d8();
  FUN_0e0b29c0();
  *(byte *)(DAT_0e0bb14c + 0xc) = *(byte *)(DAT_0e0bb14c + 0xc) & 0xfe;
  return;
}

