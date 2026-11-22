function f = fsphere(X)

if ndims(X) == 3
   x1 = X(:,:,1);
   x2 = X(:,:,2);
else
    x1 = X(1);
    x2 = X(2);
end

f = x1.^2 + x2.^2;
end
