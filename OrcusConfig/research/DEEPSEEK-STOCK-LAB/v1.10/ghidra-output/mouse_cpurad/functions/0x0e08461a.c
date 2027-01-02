
bool FUN_0e08461a(uint *param_1,uint *param_2)

{
  if (*param_1 < *param_2) {
    return false;
  }
  if (((ushort)param_2[1] & 0x7ffe) == 0) {
    return true;
  }
  return (ushort)param_1[1] <= ((ushort)param_2[1] & 0x7fff);
}

