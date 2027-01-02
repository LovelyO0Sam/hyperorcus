
void FUN_0e03f64c(void)

{
  int *piVar1;
  undefined4 uVar2;
  int *piVar3;
  
  *DAT_0e03f6f8 = 1;
  FUN_0e03f61c(3);
  FUN_0e03ca18();
  FUN_0e03f61c(4);
  piVar1 = DAT_0e03f700;
  piVar3 = DAT_0e03f6fc;
  while (piVar3 < piVar1) {
    FUN_0e03feb0(*piVar3,piVar3[1],piVar3[2],piVar3[3],piVar3[4],piVar3[5],piVar3[6],piVar3[7],
                 piVar3[8],piVar3[9]);
    *(int **)(*piVar3 + 0x54) = piVar3;
    piVar3 = piVar3 + 0xc;
  }
  FUN_0e0403f8();
  uVar2 = DAT_0e03f704;
  for (piVar3 = DAT_0e03f6fc; piVar3 < piVar1; piVar3 = piVar3 + 0xc) {
    if (piVar3[0xb] != -1 || piVar3[10] != -1) {
      if (piVar3[10] == 0 && piVar3[0xb] == 0) {
        FUN_0e0405f4();
      }
      else {
        FUN_0e040944(*piVar3 + 0x18,uVar2);
      }
    }
  }
  FUN_0e040420();
  FUN_0e03c030();
  *(byte *)(DAT_0e03f708 + 0xc) = *(byte *)(DAT_0e03f708 + 0xc) & 0xfe;
  return;
}

